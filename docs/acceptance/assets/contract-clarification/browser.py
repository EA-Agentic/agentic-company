"""Exercise the Mission contract review UI with its real API and disposable SQLite."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import socket
import tempfile
import threading
import time
from uuid import uuid4

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from playwright.sync_api import sync_playwright
import uvicorn

from agentic_company.db import MissionRow
from test_mission_tasks import approve, close, new, setup


@contextmanager
def serve(app, dist):
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/{spa_path:path}", include_in_schema=False)
    def index(spa_path: str):
        return FileResponse(dist / "index.html")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, lifespan="off", log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive()


def check(directory, width, *, policy=None):
    client, engine, factory, wid, mid, tasks, _ = setup(directory)
    try:
        approve(client, tasks)
        task = new(client, tasks, "archive")
        contracts = tasks.removesuffix("/tasks") + "/contracts"
        with factory() as session:
            mission = session.get(MissionRow, mid)
            original = mission.objective
            plan_hash = sha256(mission.proposal_json.encode()).hexdigest()
        created = client.post(contracts, json={
            "request_id": str(uuid4()), "expected_revision": 0, "source_plan_sha256": plan_hash,
            "change_summary": "Review archive policy.", "contract": {**({"native_task_policy": policy} if policy else {}),
                "original_request": original, "objective": original,
                "requirements": [{"id": "STORE", "statement": "Retain the archive after delivery."},
                                 {"id": "ERASE", "statement": "Erase the archive immediately on delivery."}],
                "criteria": [{"id":"RETENTION", "requirement_id":"STORE", "description":"Review the retention record.",
                              "evidence_class":"artifact", "check_id":"KEPT"}, {"id": "REVIEW", "requirement_id": "ERASE", "description": "Review the disposal record.",
                              "evidence_class": "artifact", "check_id": "CHECK"}]}})
        assert created.status_code == 201, created.text
        items = [
            {"target_kind": kind, "target_id": target, "check_ids": [check], "task_ids": [task["id"]]}
            for kind, target, check in [("requirement", "STORE", "KEPT"), ("criterion", "RETENTION", "KEPT"),
                                        ("requirement", "ERASE", "CHECK"), ("criterion", "REVIEW", "CHECK")]
        ]
        proof = client.post(contracts + "/1/coverage", json={
            "expected_contract_sha256": created.json()["contract_sha256"], "items": items})
        assert proof.status_code == 200, proof.text
        with serve(client.app, Path("apps/web/dist").resolve()) as url, sync_playwright() as pw:
            with pw.chromium.launch(executable_path="/usr/bin/google-chrome") as browser:
                page = browser.new_page(viewport={"width": width, "height": 844})
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(f"{url}/workspaces/{wid}/missions/{mid}")
                page.get_by_text("Plan and acceptance criteria", exact=True).click()
                page.get_by_text("Review contract requirements · Revision 1", exact=True).click()
                if policy:
                    units = "USD" if policy["budget_unit"] == "USD" else "Codex credits"
                    policy_label = page.get_by_text(f"Native Task limit per reservation: 0.000017 {units}. Tools disabled.", exact=True)
                    policy_label.wait_for()
                page.get_by_label("STORE · Retain the archive after delivery.").check()
                page.get_by_label("ERASE · Erase the archive immediately on delivery.").check()
                page.get_by_label("What needs clarification?").fill("Which retention interval governs disposal?")
                page.get_by_role("button", name="Return draft for clarification").click()
                page.get_by_text("Clarification requested · Revision 1", exact=True).click()
                page.get_by_role("textbox", name="Requirement ERASE", exact=True).fill("Erase the archive after its retention interval.")
                page.get_by_label("How was the conflict resolved?").fill("Dispose only after retention ends.")
                page.get_by_role("button", name="Submit revised draft").click()
                revision = page.get_by_text("Review contract requirements · Revision 2", exact=True)
                revision.click()
                confirm = page.get_by_label("I reviewed the revised contract and its Task coverage.")
                confirm.check()
                page.get_by_role("button", name="Confirm coverage for this revision").click()
                page.get_by_text("Recorded Task coverage", exact=True).wait_for(state="attached")
                revision.click()
                confirm.check()
                approve_revision = page.get_by_role("button", name="Approve revised contract")
                alternate = new(client, tasks, "archive-review")
                latest = client.get(contracts).json()["items"][1]
                updated = [{**item, "task_ids": [task["id"], alternate["id"]]} for item in items]
                remapped = client.post(contracts + "/2/coverage", json={
                    "expected_contract_sha256": latest["contract_sha256"], "items": updated})
                assert remapped.status_code == 200, remapped.text
                approve_revision.click()
                page.get_by_text("Review could not be confirmed.", exact=False).wait_for()
                page.get_by_role("button", name="Refresh review").click()
                page.get_by_role("button", name="Refresh review").wait_for(state="detached")
                revision.click()
                assert not confirm.is_checked()
                assert not approve_revision.is_enabled()
                confirm.check()
                approve_revision.click()
                receipt = page.get_by_text("Revised contract approved · Revision 2", exact=True)
                receipt.wait_for()
                if policy:
                    policy_label.wait_for()
                page.evaluate("window.dispatchEvent(new Event('agentic_company:session-expired'))")
                receipt.wait_for(state="detached")
                if policy:
                    policy_label.wait_for(state="detached")
                assert not errors, errors
                assert not page.evaluate("document.documentElement.scrollWidth > innerWidth")
        history = client.get(contracts).json()["items"]
        assert [(r["revision"], r["state"]) for r in history] == [(1, "superseded"), (2, "approved")]
        assert history[0]["clarification"]["requirement_ids"] == ["ERASE", "STORE"]
        assert history[1]["coverage_sha256"] != history[0]["coverage_sha256"]
        assert client.get(f"{tasks}/{task['id']}").json()["contract_revision"] == 2
        print(f"PASS {width}px: exact review, clarification, revised coverage, approval, exact Task pin")
    finally:
        close(client, engine)


if __name__ == "__main__":
    for width in (390, 1280):
        with tempfile.TemporaryDirectory() as directory:
            check(Path(directory), width)
