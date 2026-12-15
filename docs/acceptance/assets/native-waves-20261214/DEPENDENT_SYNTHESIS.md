# Dependent synthesis integration check

Source `6b6c8777dc7e893ef1fc54f12eb1d0e0a549d185`, tree `d91de01900a8f0f62a9b72d3802e4832dc696530`. The branch incorporates develop `f4edcf77f544fde95e34f6c5272b150548e2c488` and the corrected parent-consultation branch `bc869bea8dec5c3d4111d399d8361856cd06f3ba`. [The receipt](dependent-synthesis-20261215.json) records the verified selectors and counts.

At integrated pre-fix source `90051deee11d4e157aeaab3e085c0816119cdbf4`, the selected role, parent migration and native dependent wave tests produced 32 passes and 14 failures. The synthetic process privilege cursor did not model the 0148 function grants. A historical 0147 test also loaded application fixtures using the current ORM, which selects the later dependency column. The corrected test stores the receipt with the current schema, downgrades to 0147 and exercises the original retained-receipt guard at that revision. The corrected privilege fixture checks intended grants and denies misconfigured roles. No production grant changed in this recheck.

| Gate | Actual result |
| --- | --- |
| SQLite and synthetic roles | 68 passed and four restricted-PostgreSQL-only cases skipped |
| Disposable restricted PostgreSQL | 22 passed and zero skipped, including all four restricted role cases, the existing reviewed producer through its dependent native run, withdrawal before and after the provider fixture and 0147/0148 upgrade and downgrade checks |
| Disposable PostgreSQL recovery | Restored a separate cluster from a dump without ACL, verified the schema and preserved synthesis pin bytes, and re-provisioned all 13 restricted process roles |

The PostgreSQL run provisions the pinned CI database image and separate application, model, interaction and advisory roles, then runs the migration, parent-consultation, dependent-wave and continuation tests. Model responses were synthetic. The recovery rehearsal used pg_dump and pg_restore with ACL copying disabled and applied the standard role provisioning script to the restored database. The native integration exercises a single independently reviewed producer. Full DEL-04 and A-06 acceptance remains subject to their own gates and review on the integrated branch.
