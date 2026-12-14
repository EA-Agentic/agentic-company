import assert from 'node:assert/strict';
import test from 'node:test';

import { inboxAttentionPath, parseRoute, workspacePath } from '../src/routes.ts';
import { workspaceAreas, workspaceSections } from '../src/workspaceNavigation.ts';

const workspace = '00000000-0000-4000-8000-000000000001';

test('Workspace navigation groups related work while preserving direct links', () => {
    assert.deepEqual(workspaceSections.filter(section => section.area === 'tasks')
        .map(section => section.tab), ['tasks', 'projects', 'missions', 'goals']);
    assert.deepEqual(workspaceAreas.map(section => section.label),
        ['Home', 'Assistant', 'Work', 'Inbox', 'Team', 'Knowledge', 'Settings']);
    for (const section of workspaceSections) {
        const route = parseRoute(workspacePath(workspace, section.tab));
        assert.equal(route.workspaceId, workspace);
        assert.equal(route.tab, section.tab);
    }
});

test('Inbox links preserve the attention view and the existing decisions route', () => {
    assert.equal(parseRoute(workspacePath(workspace, 'reviews')).inboxView, undefined);
    assert.deepEqual(parseRoute(inboxAttentionPath(workspace)), {
        screen: 'workspace', workspaceId: workspace, tab: 'reviews', inboxView: 'attention',
    });
});

test('Command actions reflect current access and archive state', async () => {
    const {commandAvailable} = await import('../src/ui/commandAccess.ts');
    const reader = {edit: false, review: false, manage: false};
    for (const id of ['action:new-task', 'action:new-mission', 'action:new-assistant']) {
        assert.equal(commandAvailable(id, reader, false), false);
        assert.equal(commandAvailable(id, {...reader, edit: true}, false), true);
        assert.equal(commandAvailable(id, {...reader, edit: true}, true), false);
    }
    assert.equal(commandAvailable('page:reviews', {...reader, review: true}, true), true);
    assert.equal(commandAvailable('page:settings', reader, false), false);
    assert.equal(commandAvailable('page:settings', {...reader, manage: true}, true), true);
    assert.equal(commandAvailable('page:tasks', null, false), false);
});
