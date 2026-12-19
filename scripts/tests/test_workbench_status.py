"""Only read a scoped Workbench artifact after its durable receipt is present."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workbench_sandbox import WorkbenchError, _save_receipt, _write_private, sha, status


def test_status_verifies_saved_artifact_and_rejects_tampering(tmp_path):
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    scope = {"workspace_id": "store_workspace", "run_id": "inspection_run"}
    directory = root / "store_workspace.inspection_run"
    directory.mkdir(mode=0o700)
    attempt = {**scope, "version": 1, "capability": "terminal.inspect", "created_at": "2026-11-21T12:00:00Z",
        "source_sha256": "1" * 64, "manifest_sha256": "2" * 64, "sandbox_image_id": "sha256:" + "3" * 64,
        "container_name": "agentic-company-wb-" + "4" * 32}
    _save_receipt(directory / "attempt.json", attempt)
    incomplete = status(output_root=root, **scope)
    assert incomplete == {**scope, "status": "unknown", "error_code": "WORKBENCH_RESULT_UNCONFIRMED"}

    blob = b'{"fixture": "synthetic output"}'
    _write_private(directory / "command.json", blob)
    artifact = {"name": "command.json", "sha256": sha(blob), "size_bytes": len(blob)}
    _save_receipt(directory / "result.json", {**attempt, "status": "completed", "exit_code": 0, "artifact": artifact})
    assert status(output_root=root, **scope) == {**scope, "status": "completed", "artifact": artifact}

    (directory / "command.json").write_bytes(blob.replace(b"output", b"change"))
    with pytest.raises(WorkbenchError, match="WORKBENCH_ARTIFACT_INVALID"):
        status(output_root=root, **scope)


def test_status_refuses_a_run_directory_symlink(tmp_path):
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    (root / "store_workspace.inspection_run").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(WorkbenchError, match="PRIVATE_OUTPUT_DIRECTORY_REQUIRED"):
        status(output_root=root, workspace_id="store_workspace", run_id="inspection_run")


@pytest.mark.parametrize(("cleaned", "state", "reason"), [
    (True, "blocked", "SANDBOX_TIMEOUT"),
    (False, "unknown", "SANDBOX_CLEANUP_UNCONFIRMED"),
])
def test_timeout_never_publishes_output_and_unconfirmed_cleanup_is_unknown(
        tmp_path, monkeypatch, cleaned, state, reason):
    import subprocess
    from unittest.mock import Mock
    import workbench_sandbox as sandbox

    docker = Mock()
    identity = "1" * 64
    docker.call.side_effect = [
        subprocess.CompletedProcess(["create"], 0, stdout=identity.encode()),
        subprocess.TimeoutExpired(["start"], sandbox.TIMEOUT_SECONDS),
    ]
    docker.remove.return_value = cleaned
    monkeypatch.setattr(sandbox, "verified_controls", lambda *args: {"network": "none"})
    manifest = sandbox.Manifest("store_workspace", "inspection_run", "terminal.inspect", "source.txt",
                                sha(b"fixture"), "sha256:" + "a" * 64)
    result = sandbox._launch(docker, "fixture", manifest, tmp_path / "source", tmp_path / "result")
    docker.remove.assert_called_once_with("fixture", identity)
    assert result["status"] == state and result["error_code"] == reason
    assert "artifact" not in result


def test_source_symlink_blocks_before_runner_start(tmp_path):
    import workbench_sandbox as sandbox

    root = tmp_path / "output"
    root.mkdir(mode=0o700)
    outside = tmp_path / "outside"
    outside.write_bytes(b"fixture")
    worktree = tmp_path / "input"
    worktree.mkdir()
    (worktree / "source.txt").symlink_to(outside)
    manifest = sandbox.Manifest("store_workspace", "inspection_run", "terminal.inspect", "source.txt",
                                sha(b"fixture"), "sha256:" + "a" * 64)
    result = sandbox.run(manifest, manifest_sha="b" * 64, worktree=worktree, output_root=root,
                         socket=tmp_path / "no-docker")
    assert result["status"] == "blocked" and result["error_code"] == "SNAPSHOT_UNAVAILABLE"
    assert not list(root.iterdir())
