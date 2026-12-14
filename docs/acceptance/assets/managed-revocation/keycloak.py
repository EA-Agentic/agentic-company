"""Exercise an actual HTTPS Keycloak realm and production Web assets in a disposable pilot."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import secrets
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import httpx
import uvicorn
from sqlalchemy import func, select
from playwright.sync_api import TimeoutError as BrowserTimeout, sync_playwright
from starlette.applications import Starlette
from starlette.responses import FileResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from agentic_company.checkpoint_schema import provision
from agentic_company.db_role_config import DB_ROLE_FILES
from agentic_company.main import create_app
from agentic_company.oidc import SecuritySettings
from agentic_company.security_models import SecurityAuditRow
from ci_postgres_roles import database, provision_roles
from keycloak_fixture import realm_fixture


IMAGE = "quay.io/keycloak/keycloak@sha256:7e66a96e4739239070aeaf72e4c5decf0f7f682cfc725b9f7ea2b336eaba38b3"
APP_COOKIE = "__Host-agentic_company_session"


def cmd(*args, env=None, capture=False, check=True):
    return (
        subprocess.run(
            args,
            env=env,
            check=check,
            timeout=180,
            text=True,
            stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).stdout
        if capture
        else _quiet(args, env, check)
    )


def _quiet(args, env, check):
    subprocess.run(
        args, env=env, check=check, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def certs(scratch):
    cmd(
        "openssl",
        "req",
        "-x509",
        "-nodes",
        "-newkey",
        "rsa:2048",
        "-keyout",
        str(scratch / "ca.key"),
        "-out",
        str(scratch / "ca.crt"),
        "-subj",
        "/CN=Disposable QA trust root",
        "-days",
        "1",
    )
    cmd(
        "openssl",
        "req",
        "-new",
        "-nodes",
        "-newkey",
        "rsa:2048",
        "-keyout",
        str(scratch / "tls.key"),
        "-out",
        str(scratch / "tls.csr"),
        "-subj",
        "/CN=localhost",
    )
    extensions = scratch / "extensions.cnf"
    extensions.write_text(
        "subjectAltName=DNS:localhost,DNS:fixture-callback.invalid,IP:127.0.0.1\nextendedKeyUsage=serverAuth\n"
    )
    cmd(
        "openssl",
        "x509",
        "-req",
        "-in",
        str(scratch / "tls.csr"),
        "-CA",
        str(scratch / "ca.crt"),
        "-CAkey",
        str(scratch / "ca.key"),
        "-CAcreateserial",
        "-out",
        str(scratch / "tls.crt"),
        "-days",
        "1",
        "-extfile",
        str(extensions),
    )
    home = scratch / "home"
    nss = home / ".pki" / "nssdb"
    nss.mkdir(parents=True, mode=0o700)
    cmd("certutil", "-N", "-d", "sql:" + str(nss), "--empty-password")
    cmd(
        "certutil",
        "-A",
        "-d",
        "sql:" + str(nss),
        "-n",
        "Disposable QA trust root",
        "-t",
        "C,,",
        "-i",
        str(scratch / "ca.crt"),
    )
    return home


def wait_http(url, trust):
    observed = None
    with httpx.Client(verify=trust, trust_env=False, timeout=2) as client:
        for _ in range(180):
            try:
                response = client.get(url)
                if response.status_code == 200:
                    return response.json()
                observed = response.status_code
            except httpx.TransportError as error:
                observed = type(error).__name__
            time.sleep(1)
    raise RuntimeError(f"The isolated HTTPS service was unavailable ({observed})")


@contextmanager
def keycloak(scratch, identity_origin, fixture, bootstrap_password):
    name = "agentic-company-identity-pilot-" + uuid4().hex
    volume = name + "-fixture"
    network = name + "-internal"
    (scratch / "agentic-company-fixture-realm.json").write_text(json.dumps(fixture))
    bootstrap = scratch / "bootstrap.env"
    bootstrap.write_text(
        "KC_BOOTSTRAP_ADMIN_USERNAME=fixture-realm-admin\n"
        f"KC_BOOTSTRAP_ADMIN_PASSWORD={bootstrap_password}\n"
    )
    cmd("docker", "volume", "create", volume)
    try:
        cmd("docker", "network", "create", "--internal", network)
        inspected = json.loads(cmd("docker", "network", "inspect", network, capture=True))
        gateway = inspected[0]["IPAM"]["Config"][0]["Gateway"]
        cmd(
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--user",
            "0:0",
            "--entrypoint",
            "/bin/sh",
            "-v",
            str(scratch) + ":/payload:ro",
            "-v",
            volume + ":/fixture",
            IMAGE,
            "-c",
            "cp /payload/ca.crt /payload/tls.crt /payload/tls.key /payload/agentic-company-fixture-realm.json /fixture/ && "
            "chown 1000:0 /fixture/* && chmod 0600 /fixture/*",
        )
        cmd(
            "docker",
            "run",
            "--detach",
            "--name",
            name,
            "--memory",
            "1536m",
            "--cpus",
            "2",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges:true",
            "--env-file",
            str(bootstrap),
            "--network",
            network,
            "--add-host",
            f"fixture-callback.invalid:{gateway}",
            "-e",
            "KC_CACHE=local",
            "-e",
            "KC_HTTPS_PORT=8443",
            "-e",
            "KC_TRUSTSTORE_PATHS=/run/identity-fixture/ca.crt",
            "-v",
            volume + ":/run/identity-fixture:ro",
            "-v",
            volume + ":/opt/keycloak/data/import:ro",
            "-e",
            "KC_HOSTNAME=" + identity_origin,
            "-e",
            "KC_HTTP_ENABLED=false",
            "-e",
            "KC_DB=dev-file",
            "-e",
            "KC_HTTPS_CERTIFICATE_FILE=/run/identity-fixture/tls.crt",
            "-e",
            "KC_HTTPS_CERTIFICATE_KEY_FILE=/run/identity-fixture/tls.key",
            IMAGE,
            "start",
            "--import-realm",
        )
        address = cmd(
            "docker",
            "inspect",
            "--format",
            "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
            name,
            capture=True,
        ).strip()
        # Internal bridges disable published ports. Relay only the browser's
        # loopback listener; the fixture container has no external route.
        with subprocess.Popen(
            [
                "socat",
                f"TCP-LISTEN:{urlsplit(identity_origin).port},bind=127.0.0.1,reuseaddr,fork",
                f"TCP:{address}:8443",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ) as relay:
            try:
                yield name, gateway
            finally:
                relay.terminate()
    except Exception:
        state = cmd(
            "docker",
            "inspect",
            name,
            "--format",
            "{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}",
            capture=True,
            check=False,
        )
        logs = subprocess.run(
            ["docker", "logs", "--tail", "100", name], text=True, capture_output=True, timeout=10
        )
        joined = (logs.stdout + logs.stderr).lower()
        markers = [
            marker
            for marker in (
                "accessdeniedexception",
                "permission denied",
                "read-only file system",
                "unrecognized field",
                "failed to start",
                "import completed",
                "started in",
                "failed to import",
                "keystore",
                "file not found",
                "configuration validation",
                "outofmemoryerror",
            )
            if marker in joined
        ]
        print("Keycloak fixture state", state.strip(), "startup markers", markers, flush=True)
        raise
    finally:
        cmd("docker", "rm", "--force", "--volumes", name, check=False)
        cmd("docker", "volume", "rm", volume, check=False)
        cmd("docker", "network", "rm", network, check=False)


def browser_request(page, path, *, method="GET", body=None, suppress_csrf=False):
    return page.evaluate(
        """async ({path, method, body, suppress_csrf}) => {
        const headers = {};
        if (body !== null) headers['Content-Type'] = 'application/json';
        if (method !== 'GET' && !suppress_csrf) {
            const session = await (await fetch('/api/auth/session')).json();
            headers['X-CSRF-Token'] = session.csrf_token;
        }
        const response = await fetch(path, {method, headers,
            body: body !== null ? JSON.stringify(body) : undefined});
        return {status: response.status, data: response.status === 204 ? null : await response.json()};
    }""",
        {"path": path, "method": method, "body": body, "suppress_csrf": suppress_csrf},
    )


def login(page, app_origin, name, password):
    page.goto(app_origin + "/")
    with page.expect_response(lambda response: response.url == app_origin + "/api/auth/login") as start:
        page.get_by_role("link", name="Continue to sign in").click()
    url = start.value.headers["location"]
    query = parse_qs(urlsplit(url).query)
    assert query["code_challenge_method"] == ["S256"]
    assert query["redirect_uri"] == [app_origin + "/api/auth/callback"]
    try:
        page.locator("#username").wait_for(timeout=5000)
    except BrowserTimeout:
        location = urlsplit(page.url)
        print("Isolated pre-credential browser state", location.hostname, location.path, flush=True)
        raise
    page.locator("#username").fill(name)
    page.locator("#password").fill(password)
    with page.expect_response(
        lambda response: response.url.startswith(app_origin + "/api/auth/callback?")
    ) as callback:
        page.locator("#kc-login").click()
    assert callback.value.status == 302, callback.value.status
    callback_url = callback.value.url
    page.wait_for_url(app_origin + "/")
    page.get_by_role("heading", name="Your workspaces", exact=True).wait_for()
    assert browser_request(page, "/api/auth/session")["data"]["authenticated"]
    return callback_url


def run(scratch, root, build, chrome, evidence_dir):
    source = cmd("git", "rev-parse", "HEAD", capture=True).strip()
    tree = cmd("git", "rev-parse", "HEAD^{tree}", capture=True).strip()
    home = certs(scratch)
    trust = ssl.create_default_context(cafile=str(scratch / "ca.crt"))
    identity_origin, app_origin = f"https://localhost:{port()}", f"https://localhost:{port()}"
    assert identity_origin != app_origin
    issuer = identity_origin + "/realms/agentic-company-fixture"
    client_secret = secrets.token_urlsafe(40)
    bootstrap_password = secrets.token_urlsafe(40)
    fixture = realm_fixture(app_origin, client_secret)
    fixture["clients"][0]["attributes"].update(
        {
            "backchannel.logout.url": f"https://fixture-callback.invalid:{urlsplit(app_origin).port}/api/auth/backchannel-logout",
            "backchannel.logout.session.required": "true",
        }
    )
    users = {}
    for user in fixture["users"]:
        password = secrets.token_urlsafe(24)
        user.update(
            id=str(uuid4()),
            firstName="Synthetic",
            lastName=user["username"],
            email=user["username"] + "@example.invalid",
            credentials=[{"type": "password", "value": password, "temporary": False}],
        )
        users[user["username"]] = (user["id"], password)
    with keycloak(scratch, identity_origin, fixture, bootstrap_password) as (
        identity_name,
        gateway,
    ), database() as (
        owner,
        db_port,
    ):
        metadata = wait_http(issuer + "/.well-known/openid-configuration", trust)
        assert metadata["issuer"] == issuer
        cmd(
            sys.executable,
            "-m",
            "alembic",
            "-c",
            str(root / "apps/api/alembic.ini"),
            "upgrade",
            "head",
            env={**os.environ, "DATABASE_URL": owner},
        )
        provision(owner)
        urls = {
            role: f"postgresql+psycopg://{role}:{secrets.token_urlsafe(32)}@127.0.0.1:{db_port}/agentic_company"
            for role in DB_ROLE_FILES.values()
        }
        provision_roles(owner, urls, root / "scripts/db_role_grants.sql")
        os.environ["AGENTIC_COMPANY_DB_BOOTSTRAP"] = "false"
        os.environ["AGENTIC_COMPANY_EXPECTED_DB_ROLE"] = "agentic_company_api"
        security = SecuritySettings(
            mode="oidc",
            issuer=issuer,
            client_id="agentic-company-browser",
            audience="agentic-company-api",
            public_url=app_origin,
            client_secret=client_secret,
            backchannel_logout=True,
            admin_subjects=frozenset({users["fixture-bootstrap"][0]}),
        )
        app = create_app(
            urls["agentic_company_api"],
            security_settings=security,
            oidc_transport=httpx.HTTPTransport(verify=trust, trust_env=False),
        )

        async def spa(request):
            path = request.path_params.get("path", "")
            return FileResponse(
                build / path if path in ("agentic-company.svg", "favicon.ico") else build / "index.html"
            )

        web = Starlette(
            routes=[
                Mount("/assets", app=StaticFiles(directory=build / "assets")),
                Route("/", spa),
                Route("/{path:path}", spa),
            ]
        )

        async def dispatch(scope, receive, send):
            if scope.get("type") == "http" and scope["server"][0] == gateway:
                if scope["path"] != "/api/auth/backchannel-logout" or scope["method"] != "POST":
                    await send({"type": "http.response.start", "status": 404, "headers": []})
                    await send({"type": "http.response.body", "body": b""})
                    return
            if scope["type"] != "http" or scope["path"].startswith("/api/"):
                await app(scope, receive, send)
            else:
                await web(scope, receive, send)

        config = uvicorn.Config(
            dispatch,
            host="127.0.0.1",
            port=urlsplit(app_origin).port,
            ssl_keyfile=str(scratch / "tls.key"),
            ssl_certfile=str(scratch / "tls.crt"),
            access_log=False,
            log_level="critical",
        )
        server = uvicorn.Server(config)
        listeners = []
        for address in ("127.0.0.1", gateway):
            listener = socket.socket()
            listener.bind((address, urlsplit(app_origin).port))
            listener.listen()
            listeners.append(listener)
        thread = threading.Thread(target=server.run, kwargs={"sockets": listeners}, daemon=True)
        thread.start()
        try:
            wait_http(app_origin + "/api/auth/session", trust)
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    executable_path=chrome,
                    env={**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config")},
                )
                try:
                    contexts = {}

                    def sign_in(alias, user):
                        context = browser.new_context(
                            viewport={"width": 390, "height": 844}, service_workers="block"
                        )
                        page = context.new_page()
                        callback = login(page, app_origin, user, users[user][1])
                        contexts[alias] = (context, page)
                        return page, callback

                    admin, _ = sign_in("admin", "fixture-bootstrap")
                    created = browser_request(
                        admin,
                        "/api/workspaces",
                        method="POST",
                        body={"name": "Managed revocation fixture", "blueprint_id": "collaborative-team"},
                    )
                    assert created["status"] == 201, created["status"]
                    root = "/api/workspaces/" + created["data"]["id"]
                    rules = [
                        {"kind": "group", "value": "/fixture/viewers", "role": "viewer"},
                        {"kind": "group", "value": "/fixture/editors", "role": "viewer"},
                        {"kind": "group", "value": "/fixture/reviewers", "role": "viewer"},
                    ]
                    proposal = {"issuer": issuer, "version": 1, "rules": rules}
                    preview = browser_request(
                        admin, root + "/identity/mapping-preview", method="POST", body=proposal
                    )
                    assert preview["status"] == 200
                    policy = browser_request(
                        admin,
                        root + "/identity/managed-mapping",
                        method="PUT",
                        body={
                            **proposal,
                            "expected_proposal_sha256": preview["data"]["proposal_sha256"],
                            "enabled": True,
                        },
                    )
                    assert policy["status"] == 200
                    group_page, _ = sign_in("group", "fixture-viewer")
                    logout_page, _ = sign_in("logout", "fixture-editor")
                    disabled_page, _ = sign_in("disabled", "fixture-reviewer")
                    read = root + "/capabilities"
                    for page in [group_page, logout_page, disabled_page]:
                        caps = browser_request(page, read)
                        assert (
                            caps["status"] == 200
                            and caps["data"]["role"] == "viewer"
                            and not caps["data"]["edit"]
                        )
                        refused = browser_request(page, root + "/missions", method="POST", body={})
                        assert refused["status"] == 403
                    group_page.goto(app_origin + "/workspaces/" + created["data"]["id"] + "/overview")
                    group_page.get_by_text("Read-only directory lease.", exact=False).wait_for()
                    before = evidence_dir / "managed-viewer.png"
                    evidence_dir.mkdir(parents=True, exist_ok=True)
                    group_page.locator("main").screenshot(path=str(before), animations="disabled")
                    results = {
                        "verified_source": source,
                        "verified_tree": tree,
                        "role": "agentic_company_api",
                        "keycloak_image": IMAGE,
                        "initial_viewer_and_write_denial": True,
                    }
                    with httpx.Client(verify=trust, trust_env=False, timeout=15) as provider:
                        token = provider.post(
                            identity_origin + "/realms/master/protocol/openid-connect/token",
                            data={
                                "grant_type": "password",
                                "client_id": "admin-cli",
                                "username": "fixture-realm-admin",
                                "password": bootstrap_password,
                            },
                        )
                        token.raise_for_status()
                        provider.headers["Authorization"] = "Bearer " + token.json()["access_token"]
                        api = identity_origin + "/admin/realms/agentic-company-fixture"
                        uid = users["fixture-viewer"][0]
                        group = provider.get(api + "/users/" + uid + "/groups")
                        group.raise_for_status()
                        gid = next(g["id"] for g in group.json() if g["path"] == "/fixture/viewers")
                        start = time.monotonic()
                        provider.delete(api + "/users/" + uid + "/groups/" + gid).raise_for_status()
                        disabled = users["fixture-reviewer"][0]
                        provider.put(api + "/users/" + disabled, json={"enabled": False}).raise_for_status()
                        signed_logout = time.monotonic()
                        provider.post(
                            api + "/users/" + users["fixture-editor"][0] + "/logout"
                        ).raise_for_status()
                        end = time.monotonic() + 15
                        while browser_request(logout_page, read)["status"] == 200 and time.monotonic() < end:
                            time.sleep(0.25)
                        assert (
                            browser_request(logout_page, read)["status"] == 401
                        ), "signed logout not delivered"
                        with app.state.security.factory() as session:
                            logout_receipts = session.scalar(
                                select(func.count())
                                .select_from(SecurityAuditRow)
                                .where(
                                    SecurityAuditRow.action == "oidc_backchannel_logout",
                                    SecurityAuditRow.status_code == 204,
                                )
                            )
                        assert logout_receipts >= 1
                        results["signed_logout_receipts"] = logout_receipts
                        results["signed_logout_observed_seconds"] = round(time.monotonic() - signed_logout, 3)
                    assert browser_request(admin, read)["status"] == 200
                    cmd("docker", "stop", identity_name)
                    pending = {"group_removed": group_page, "account_disabled": disabled_page}
                    print(
                        "Provider logout verified; measuring group and disabled-user lease expiry", flush=True
                    )
                    while pending and time.monotonic() - start < 185:
                        for label, page in list(pending.items()):
                            status = browser_request(page, read)["status"]
                            if status in {401, 403, 404}:
                                results[label + "_observed_seconds"] = round(time.monotonic() - start, 3)
                                results[label + "_status"] = status
                                del pending[label]
                            else:
                                assert status == 200
                        if pending:
                            time.sleep(1)
                    assert not pending, sorted(pending)
                    hidden = group_page.get_by_text(
                        "Workspace content hidden until access is confirmed.", exact=False
                    )
                    hidden.wait_for(timeout=16000)
                    group_page.locator("main").screenshot(
                        path=str(evidence_dir / "revoked-viewer.png"), animations="disabled"
                    )
                    results["workspace_content_hidden"] = True
                    assert browser_request(admin, read)["status"] == 200
                    results["independent_manual_admin_preserved"] = True
                    results["directory_outage_did_not_renew_lease"] = True
                    evidence_dir.mkdir(parents=True, exist_ok=True)
                    (evidence_dir / "keycloak-results.json").write_text(json.dumps(results, indent=2) + "\n")
                    print(json.dumps(results), flush=True)
                finally:
                    browser.close()
        finally:
            server.should_exit = True
            thread.join(10)
            for listener in listeners:
                listener.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python keycloak.py OUTPUT_DIRECTORY")
    root = Path.cwd()
    evidence = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix="managed-identity-") as directory:
        run(
            Path(directory),
            root,
            root / "apps/web/dist",
            os.getenv("CHROME_EXECUTABLE", "/usr/bin/google-chrome"),
            evidence,
        )
