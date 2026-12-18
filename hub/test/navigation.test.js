import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

test('navigation keeps reference order, design names and additional designs', async t => {
  const root = await mkdtemp(join(tmpdir(), 'nav-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(join(root, 'tech-tree.json'), JSON.stringify([{race:'High Elves'}, {race:'Humans'}]));
  const { navigationRaces } = await import('../server/navigation.js');
  const designs = [{id:'other', name:'Other'}, {id:'high-elves', name:'Elves', draft:true}];
  assert.deepEqual(await navigationRaces(root, designs), [
    {id:'high-elves', name:'Elves'}, {id:'humans', name:'Humans'}, {id:'common', name:'Common'},
    {id:'other', name:'Other'}
  ]);
});
