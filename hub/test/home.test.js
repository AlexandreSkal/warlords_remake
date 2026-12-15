import test from 'node:test';
import assert from 'node:assert/strict';

test('recent milestones preserve newest-first order and stop at the next section', async () => {
  const { recent } = await import('../server/home.js');
  const source = ['## Done (milestones)', '', '| Commit | What |', '|---|---|',
    '| T042 merge | HUD |', '| abc | Fix T040 |', '| a | Third |', '| b | Fourth |', '| c | Fifth |',
    '| d | Older |', '## Other', '| x | Unrelated |'].join('\r\n');
  assert.deepEqual(recent(source).map(row => [row.id,row.title]), [
    ['T042','HUD'], ['T040','Fix T040'], [null,'Third'], [null,'Fourth'], [null,'Fifth'],
  ]);
  assert.deepEqual(recent('## Other\n| x | Unrelated |'), []);
});

test('next up skips waiting, non-Codex and dependency-blocked tasks', async () => {
  const { nextUp } = await import('../server/home.js');
  const task = (id,status,extra = {}) => ({id,status,implementer:'codex',depends_on:[],...extra});
  const tasks = [task('T001','todo',{depends_on:['T002']}),task('T002','done'),
    task('T003','todo',{depends_on:['T999']}),task('T004','review',{category:'Todo by user'}),
    task('T005','todo',{implementer:'other'}),task('T006','in-progress'),task('T007','review'),
    task('T008','changes'),task('T009','blocked'),task('T010','todo'),task('T011','todo')];
  assert.deepEqual(nextUp(tasks).map(t => t.id), ['T007','T008','T006','T001','T010']);
});

test('owner approval follows technical review, with the latest verdict taking precedence', async () => {
  const { homeBoard } = await import('../server/home.js');
  const rows = ['T001','T002','T003','T004'].map(id => ({ id, status:'review', implementer:'codex',
    category:'Todo by user', depends_on:[] }));
  const bodies = { T001:'', T002:'VERDICT: approve', T003:'VERDICT: approve\nVERDICT: request changes', T004:'' };
  const result = await homeBoard(rows, async id => ({
    frontMatter:{needs_owner_approval:true, waiting_on:id === 'T004' ? 'owner' : ''},
    body:'## Review\n' + bodies[id],
  }));
  assert.deepEqual(result.next.map(t => t.id), ['T001','T003']);
  assert.deepEqual(result.owner.map(t => t.id), ['T002','T004']);
});
