"""Broad A-04 requirement beyond the bounded cardinality correction."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "compact-thread-20261207" / "a04"))
from test_plan_coverage import cover, draft, mission, new  # noqa: E402,F401


def test_incompatible_exclusive_formats_require_clarification(mission):
    client, _, _, _, tasks = mission
    task = new(client, tasks, "deliver")
    contracts = tasks.removesuffix("/tasks") + "/contracts"
    revision = draft(mission, [
        "The single final delivery must be exclusively a PDF file.",
        "The same single final delivery must be exclusively a CSV file.",
    ])
    approval = client.post(contracts + "/1/approve", json=cover(client, contracts, revision, [task["id"]]))
    state = client.get(contracts).json()["items"][0]["state"]
    bound = client.get(f"{tasks}/{task['id']}").json()["contract_revision"]
    assert (approval.status_code, state, bound) == (409, "draft", None)
