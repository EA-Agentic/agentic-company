# DEL-05 parent consultation

The child produced a synthetic native answer through the model dispatcher. Its document was explicitly attached, independently reviewed and returned. The current parent shows zero outstanding delegated children and the expected immutable document receipt. A parent consultation selecting the exact returned collaboration then gets HTTP 409, `Verified child return required before continuation`. `mission_tasks.py` and `collaboration_worker.py` accept an advisory return in that path. `MissionTaskBoard.tsx` only offers the consultation action for an advisory return.

[Reproduction](test_parent_document.py) and [original measured failures](baseline.json) use a disposable, freshly populated workspace and an injected provider. Both database selections run the full normal API setup. Parent delivery remains incomplete at this baseline. The scope of this evidence is selection for an authenticated parent follow-up, not a third-party provider call.

```sh
export PYTHONPATH=apps/api:scripts:apps/api/tests
case=docs/acceptance/assets/document-parent-20261214/test_parent_document.py
python -m pytest -q "$case"
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/document-parent.xml "$case"
```

At `c046fb9beadd69a4b6a076fb6f6087f47c4f5ede`, three additional cases verified that changing only the child Project, the accepted recipient state or the child Task version makes the previous receipt unavailable. The parent waits for that child again and the interaction listing withholds the previous digests. Both [database runs](fences.json) passed all three. The SQLite filter deselected the separate original failing positive-consumption case. These scope checks do not change that verdict.
