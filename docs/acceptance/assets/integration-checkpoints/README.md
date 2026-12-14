# Integrated candidate inspection

The release inspector on a clean checkout of develop
`2c71f1dcd619d5a7d56b68fad8730b74598466e8` (tree
`36188aed120034a77c62329fbb5d3505a1028c74`) exited 2. The canonical
ledger contained 48 accepted cards of 171. The inspector reported
`PROGRAM_CARDS_NOT_ACCEPTED` and `INTEGRATED_EVIDENCE_PACKET_MISSING`.
[Full result](candidate-2c71f1dc.json).

Reproduce with Python 3.12 from the clean candidate checkout:

```sh
python scripts/release_candidate.py
```

The earlier inspection at `4230001ec62cd900d98faef17ac251fb5b217f20`
reported 45/171 and the same two blockers on Python 3.12. The system Python
3.10 could not import tomllib and did not execute the inspector. Only the
successful inspection with an explicit blocked verdict counts as evidence
of the candidate's state.

The inspector computes canonical status and source/dependency identifiers.
It does not run release journeys, verify signatures or qualify production.
