# Native Task restart packet

A newly admitted native text Task starts with one bounded message containing its Mission objective, Task, assigned requirements and decisions, acceptance criteria, constraints, output contract and exact approved plan and contract digests. Packet schema 2 also records the digest of the ordered, exact approved source declarations, the empty prerequisite list of the eligible leaf and its proved-unsent restart boundary. The independent worker verifies the Task generation, recorded prompt and checkpoint against current authority before dispatch. The source digest grants no access. Private conversations, source identifiers and source bytes are not sent as part of this metadata.

Historical Task prompts remain pinned to their original bytes; a continuation uses the persisted prompt without rebuilding it from version 2. Advisory dependency receipts use the existing advisory context packet. A typed document or QA prerequisite continues to block native leaf admission. Reading raw referenced content or consuming an arbitrary dependency graph requires a separately approved implementation.

The test starts an unrelated private conversation, admits a new Task with a declared artifact, pauses before send and checks that missing and wrong checkpoints cannot consume the confirmation. It then admits the unchanged checkpoint. A fresh spawned Python process creates its own model-worker engine and connection pool and dispatches exactly the original reviewed prompt. Withdrawing the declared input before the new worker runs instead results in zero sends and a settled reservation.

```bash
export PYTHONPATH=apps/api:scripts:apps/api/tests
python -m pytest -q apps/api/tests/test_task_packet_handoff.py
python docs/acceptance/assets/contract-input-20261207/rehearse_postgres.py /tmp/native-packet.xml apps/api/tests/test_task_packet_handoff.py
```
