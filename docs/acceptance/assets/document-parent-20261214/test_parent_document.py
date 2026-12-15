"""Keep the archived DEL-05 selectors runnable after promotion into the API suite."""

from test_parent_document_consultations import (
    test_model_bridge_rechecks_parent_document,
    test_parent_consultation_uses_exact_reviewed_document,
    test_parent_withholds_previously_accepted_document_when_scope_changes,
)
from test_task_document_returns import delegation, master_key  # noqa: F401
