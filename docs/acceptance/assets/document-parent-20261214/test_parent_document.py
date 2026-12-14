"""Exercise a reviewed child document through the normal parent consultation entry point."""
from uuid import uuid4

import pytest

from agentic_company.db import CollaborationRequestRow, MissionTaskRow

from test_model_connections import master_key  # noqa: F401
from test_task_document_returns import attachment, delegation, review  # noqa: F401


def approved_return(delegation):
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
    return api, parent, child, link, current, doc, returned.json()


def test_parent_consultation_uses_exact_reviewed_document(delegation):
    api, parent, child, link, current, _, _ = approved_return(delegation)
    admitted = api.post(parent+'/consult', json={
        'expected_version': current['version'], 'request_key': str(uuid4()),
        'to_agent_id': child['owner_agent_id'], 'purpose': 'Use the exact reviewed child document reference',
        'expected_result': 'Provide parent follow-up against that exact document', 'delegation_return_id': link,
    })
    assert admitted.status_code == 202, admitted.text


@pytest.mark.parametrize('change', ['project', 'recipient', 'child-version'])
def test_parent_withholds_previously_accepted_document_when_scope_changes(delegation, change):
    api, parent, child, link, _, doc, receipt = approved_return(delegation)
    if change == 'project':
        root = f"/api/workspaces/{delegation['wid']}/projects"
        created = api.post(root, json={'name': 'Independent scope', 'request_id': str(uuid4())})
        assert created.status_code == 201, created.text
        linked = api.put(f"{root}/{created.json()['id']}/tasks/{child['id']}")
        assert linked.is_success, linked.text
    else:
        # Simulate the recorded recipient lifecycle or Task revision changing after handoff.
        with delegation['factory'].begin() as session:
            if change == 'recipient':
                session.get(CollaborationRequestRow, link).state = 'pending'
            else:
                session.get(MissionTaskRow, child['id']).version += 1
    refreshed = api.get(parent)
    assert refreshed.status_code == 200 and refreshed.json()['waiting_for_delegated_child_ids'] == [child['id']]
    links = api.get(parent+'/interactions')
    assert links.status_code == 200
    assert receipt['receipt_sha256'] not in links.text and doc['content_sha256'] not in links.text
