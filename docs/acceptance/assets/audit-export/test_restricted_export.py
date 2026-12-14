"""Run the same export contract using the API's restricted PostgreSQL role."""
import os

import pytest

from test_security import (
    secured_client,
    signing_key,  # noqa: F401
    test_audit_export_is_bounded_filtered_scoped_and_recorded as check_export,
)


def test_scoped_export_uses_restricted_api(signing_key, monkeypatch):
    url = os.getenv("AGENTIC_COMPANY_TEST_DB_API_URL")
    if not url:
        pytest.skip("Disposable restricted PostgreSQL API role required")
    with secured_client(url, signing_key) as secured:
        check_export(secured, monkeypatch)
