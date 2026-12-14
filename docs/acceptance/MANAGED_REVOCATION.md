# Directory membership revocation

A disposable HTTPS Keycloak realm assigned three independent users a native managed Viewer lease. All three reached the real capability endpoint and received a denial when attempting to create a Mission. The production web build showed the managed access source on a 390 by 844 CSS-pixel viewport. A separately granted workspace administrator retained access throughout.

The fixture removed one group membership, disabled a second user and requested provider logout for a third. The logout request produced a verified back-channel audit receipt and invalidated the application session. The fixture then stopped its own identity-provider container. The first two users lost access at the native lease boundary while the application and restricted PostgreSQL remained available. The browser withdrew workspace content. These elapsed times describe one local rehearsal. They do not establish an operational SLA.

| Check | Result |
|---|---|
| Signed provider logout | HTTP 401 in 1.007 s with one audit receipt |
| Removed directory group and disabled user | HTTP 403 after 172.825 s and 176.310 s respectively during the outage |
| Delivery before response headers | HTTP 403 with zero protected body bytes |
| Delivery after response headers | The first authorized chunk reached the caller. Revocation suppressed the remaining chunk. |
| Authority store unavailable | HTTP 503 with zero protected body bytes |
| Queued model work | Removal or downgrade of an admitted editor after claim prevents the provider call and publication and releases the reservation. The managed Viewer role cannot enqueue model work. |
| Manual membership | The independent administrator retained access |

## Reproduce

From the exact source in the [machine receipt](assets/managed-revocation/keycloak-results.json), install the repository Python and frontend test dependencies. On Linux, provide Docker, OpenSSL, NSS certutil, socat, Google Chrome and Node 24. The fixture creates a dedicated internal Docker network, ephemeral TLS trust and isolated PostgreSQL credentials, then removes its containers. Set CHROME_EXECUTABLE for a compatible Chrome installation at a different path.

```sh
(cd apps/web && npm ci && npm run build)
export PYTHONPATH=apps/api:apps/api/tests:scripts
python docs/acceptance/assets/managed-revocation/keycloak.py /tmp/managed-revocation-results
python -m pytest -q apps/api/tests/test_managed_read_delivery.py \
  apps/api/tests/test_chat_dispatch.py::test_membership_change_after_claim_blocks_plain_chat \
  apps/api/tests/test_identity_revision_acceptance.py::test_signed_membership_reconciliation_requires_review_and_preserves_manual_role
```

[Focused suite results](assets/managed-revocation/focused-suites.json) are bound to commit `db2d7c968003dec61c050970252f58f68753197a`, tree `b034ab271d9805b0a601cae8e9e2fc52212301d5`. The focused SQLite selection passed all six cases. Restricted PostgreSQL passed the three delivery cases and the signed membership reconciliation case. Neither selection had skips or failures. The full workflow exercises its own defined selections. The purpose-built streaming fixture exposes controlled chunks through the real delivery middleware. No production service or provider traffic was used.

[Before withdrawal](assets/managed-revocation/managed-viewer.png) · [After withdrawal](assets/managed-revocation/revoked-viewer.png)

## Historical fixture failures

The first stream fixture waited for a chunk even when authorization had already prevented the response from opening. The corrected test waits for chunk delivery only in the after-headers case. A preliminary Keycloak startup deadline expired during cold boot. An intermediate private-network run needed a separate localhost relay. The final fixture waits for provider readiness and owns its loopback relay. Existing security assertions were retained.
