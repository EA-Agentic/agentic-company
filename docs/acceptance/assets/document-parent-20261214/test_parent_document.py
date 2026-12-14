"""Exercise a reviewed child document through the normal parent consultation entry point."""
from uuid import uuid4

from test_model_connections import master_key  # noqa: F401
from test_task_document_returns import attachment, delegation, review  # noqa: F401


def test_parent_consultation_uses_exact_reviewed_document(delegation):
    api, docs, parent = delegation['client'], delegation['documents'], delegation['parent_url']
    child = delegation['child']
    created = api.post(docs, json=attachment(delegation))
    assert created.status_code == 201, created.text
    doc = created.json()
    accepted = review(api, docs, doc)
    assert accepted.status_code == 201, accepted.text
    state = api.get(parent).json()
    link = delegation['collaboration']
    returned = api.post(f'{parent}/interactions/{link}/document-return', json={
        'request_id': str(uuid4()), 'output_id': doc['id'], 'expected_revision': doc['revision'],
        'expected_sha256': doc['content_sha256'], 'expected_review_version': 1, 'confirm': True,
        'parent_version': state['version'], 'child_version': child['version'],
    })
    assert returned.status_code == 201, returned.text
    current = api.get(parent).json()
    assert current['waiting_for_delegated_child_ids'] == []
    admitted = api.post(parent+'/consult', json={
        'expected_version': current['version'], 'request_key': str(uuid4()),
        'to_agent_id': child['owner_agent_id'], 'purpose': 'Use the exact reviewed child document reference',
        'expected_result': 'Provide parent follow-up against that exact document', 'delegation_return_id': link,
    })
    assert admitted.status_code == 202, admitted.text
