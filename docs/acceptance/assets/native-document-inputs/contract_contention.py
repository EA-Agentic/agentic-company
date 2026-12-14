"""Synchronize the two SQLite insert attempts during this specific regression."""
from threading import Barrier, BrokenBarrierError

import pytest
from sqlalchemy import event
from sqlalchemy.engine import Engine


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    if item.name != "test_concurrent_contract_change_and_stale_admission_cannot_expand_active_scope":
        yield
        return
    gate = Barrier(2, timeout=1.5)

    def before_insert(conn, cursor, statement, params, context, many):
        if conn.dialect.name == "sqlite" and statement.lower().startswith("insert into mission_contract_revisions"):
            try:
                gate.wait()
            except BrokenBarrierError:
                # The serialized first writer can commit after the bounded wait.
                pass

    event.listen(Engine, "before_cursor_execute", before_insert)
    try:
        yield
    finally:
        event.remove(Engine, "before_cursor_execute", before_insert)
