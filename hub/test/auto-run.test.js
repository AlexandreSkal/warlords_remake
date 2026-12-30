// "Do everything" (T650): one chat takes a unit from where it is to the game, and a reviewer
// agent approves each result in the place of the owner.
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { cp, mkdir, mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { addFile, approveVersion, createArt, readArt, setAuto } from '../server/art.js';
import { buildAutoPrompt, leftOf } from '../server/auto-run.js';
import { hubServer } from '../e2e/hub-server.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const archer = { race: 'wood-elves', unit: 'archer' };
const promptOf = args => args[args.indexOf('--prompt') + 1];

async function folder(t) {
  const root = await mkdtemp(join(tmpdir(), 'hub-auto-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const content = join(root, 'content');
  const media = join(root, 'media');
  await mkdir(join(content, 'art'), { recursive: true });
  await cp(join(hub, '../content/art/unit-standard.json'), join(content, 'art/unit-standard.json'));
  await createArt(content, { ...archer, name: 'Archer' });
  const add = (stage, slot, extra = {}) => addFile({ content, media }, { ...archer, stage, slot, name: 'sheet.png', data: Buffer.from(slot), ...extra });
  const cli = (...args) => promisify(execFile)(process.execPath, [join(hub, 'server/art-cli.js'), ...args],
    { env: { ...process.env, HUB_CONTENT_DIR: content, HUB_ART_MEDIA_DIR: media } }).then(({ stdout }) => stdout, error => { throw new Error(error.stderr); });
  return { content, add, cli, art: () => readArt(content, archer) };
}

test('the reviewer approves only while the owner lets it, and says why', async t => {
  const { content, add, cli, art } = await folder(t);
  await add('concept', 'option-a');
  const approve = (...extra) => cli('approve', 'wood-elves', 'archer', 'concept', 'option-a', 'v001', '--by', 'reviewer', ...extra);
  await assert.rejects(approve('--reason', 'Every part is there'), /The owner did not press "Do everything"/);
  assert.equal((await art()).slots['concept/option-a'].approved, null);

  await setAuto(content, { ...archer, on: true });
  await assert.rejects(approve(), /Provide a reason/);
  await approve('--reason', 'Every part is there');
  const [version] = (await art()).slots['concept/option-a'].versions;
  assert.deepEqual([version.approval.by, version.approval.reason], ['reviewer', 'Every part is there']);

  await cli('auto', 'wood-elves', 'archer', 'end');
  assert.equal((await art()).auto, undefined);
  await assert.rejects(approve('--reason', 'Again'), /did not press/);

  // The owner has the last word: his approval takes the place of the reviewer's.
  await approveVersion(content, { ...archer, stage: 'concept', slot: 'option-a', version: 'v001' });
  assert.equal((await art()).slots['concept/option-a'].versions[0].approval, undefined);
});

test('what is made already is found by name in every unit, with its picture and model', async t => {
  const { add, cli } = await folder(t);
  await add('concept', 'sword');
  await add('model', 'sword', { name: 'sword-high.glb', note: 'Long blade\nTripo task 1' });
  await add('model', 'shield', { name: 'shield.glb', verdict: { result: 'hard_fail', reason: 'Melted' } });
  await add('model', 'light', { name: 'light.glb' });
  const all = await cli('parts');
  assert.match(all, /wood-elves\/archer model\/sword@v001 \(in review\): Long blade$/m);
  assert.match(all, /picture: .*concept\/sword\/v001\/sheet\.png/);
  assert.match(all, /model: .*model\/sword\/v001\/sword-high\.glb/);
  assert.doesNotMatch(all, /model\/(shield|light)/, 'a failed one and the whole unit are not parts');
  assert.match(await cli('parts', 'Sword', 'blade'), /model\/sword/);
  assert.match(await cli('parts', 'spear'), /^Nothing made/);
  assert.match(await cli('parts', 'word'), /^Nothing made/, 'a pike is not a spike');
});

test('a version that failed its check is not approved by the reviewer either', async t => {
  const { content, add, cli } = await folder(t);
  await setAuto(content, { ...archer, on: true });
  await add('concept', 'option-a', { verdict: { result: 'hard_fail', reason: 'Two heads' } });
  await assert.rejects(cli('approve', 'wood-elves', 'archer', 'concept', 'option-a', 'v001', '--by', 'reviewer', '--reason', 'Fine'), /hard failure/);
});

test('what is left counts the stages and what goes beside them', () => {
  const stages = (...states) => states.map((state, index) => ({ id: 's' + index, name: 'Stage ' + index, state }));
  const vfx = (...states) => ({ stages: stages(...states) });
  const unit = { kind: 'unit' };
  assert.deepEqual(leftOf(unit, { stages: stages('done', 'now', 'todo') }, { voice: { state: 'todo' }, picture: { state: 'review' }, vfx: vfx('todo', 'todo') }),
    ['Stage 1', 'Stage 2', 'Voice', 'Picture', 'VFX']);
  assert.deepEqual(leftOf(unit, { stages: stages('done') }, { voice: { state: 'done' }, picture: null, vfx: vfx('todo', 'todo') }), [],
    'many units have no effect: that alone does not leave a finished unit open');
  assert.deepEqual(leftOf(unit, { stages: stages('done') }, { vfx: vfx('done', 'now') }), ['VFX']);
  assert.deepEqual(leftOf({ kind: 'building' }, { stages: stages('done'), levels: [{ level: 1, stages: stages('done') }, { level: 2, stages: stages('now') }] }, { upgrades: { state: 'todo' } }),
    ['Stage 0', 'Upgrades'], 'a level above that is not made');
  assert.equal(leftOf({ kind: 'screen', race: 'ui' }, { stages: stages('now') }, {}), null, 'a screen has no 3D model');
});

test('the orders name only what is left, for each level of a building', async () => {
  const standard = JSON.parse(await readFile(join(hub, '../content/art/building-standard.json'), 'utf8'));
  const art = { kind: 'building', race: 'dwarves', unit: 'citadel', unitId: 'bkp0', name: 'Citadel', slots: {} };
  const state = (id, value) => ({ id, name: id, state: value });
  const flows = { stages: [state('model', 'done'), state('game', 'done')],
    levels: [{ level: 1, stages: [state('model', 'done'), state('game', 'done')] }, { level: 2, stages: [state('model', 'now'), state('game', 'todo')] }] };
  const orders = buildAutoPrompt(art, { flows, left: ['Voice', 'Picture'], levels: { count: 2, kind: 'upgrade', steps: standard.levels?.steps ?? [] } });
  assert.match(orders, /voice-cli\.js dwarves citadel/);
  assert.match(orders, /picture-cli\.js dwarves citadel --painted/);
  assert.match(orders, /make level 2/);
  assert.match(orders, /reuse check/i, 'level 2 still needs its model');
  const last = { stages: [state('model', 'done'), state('game', 'now')] };
  assert.doesNotMatch(buildAutoPrompt(art, { flows: last, left: ['game'] }), /reuse check/i, 'nothing is modelled any more');
  assert.doesNotMatch(orders, /Base prompt of the race|VFX:|From the sides, make the high detail model of the finished building/);
});

test('one press orders everything that is left, with a reviewer, and nothing else runs beside it', async t => {
  const { call, pair, add, calls, finish, art, setState } = await hubServer(t);
  assert.equal((await call('/api/runs', { ...archer, auto: true })).status, 401, 'only a paired device');
  await pair();
  assert.deepEqual((await call('/api/flow/wood-elves/archer')).data.auto.left, ['Options', 'Concept', 'Views', '3D', 'Rig', 'Animation', 'Unreal', 'VFX']);

  await setState({ agents: [], down: true });
  assert.equal((await call('/api/runs', { ...archer, auto: true })).status, 503);
  assert.equal((await art()).auto, undefined, 'no chat, no permission');
  await setState({ agents: [] });

  const { status, data } = await call('/api/runs', { ...archer, auto: true, note: 'Green cloak' });
  assert.equal(status, 201, data.error);
  assert.deepEqual([data.auto, data.stage, data.name], [true, null, 'Archer · Everything']);
  assert.ok((await art()).auto.started);
  const prompt = promptOf((await calls('launch')).at(-1));
  for (const part of [/art-reviewer/, /art-cli\.js parts/, /reuse check/i, /Green cloak/, /concept\/option-a/, /Tripo/, /ue_unit_audit\.py/, /`vfx\/attack`/, /--by reviewer/, /auto wood-elves archer end/, /agents\/new-task\.sh claude/]) assert.match(prompt, part);
  assert.doesNotMatch(prompt, /Never approve for the owner|the owner starts the next one there|owner accepted the stages/);

  for (const other of [{ stage: 'options' }, { vfx: 'concept' }, { auto: true }]) {
    assert.match((await call('/api/runs', { ...archer, ...other })).data.error, /already working on Archer/);
  }
  await finish();
  // It goes on from where the unit is: what is made is not ordered again.
  for (const letter of 'abc') await add('concept/option-' + letter);
  await approveVersionOf(await art());
  assert.equal((await call('/api/runs', { ...archer, auto: true })).status, 201);
  const second = promptOf((await calls('launch')).at(-1));
  assert.match(second, /reuse check/i);
  assert.doesNotMatch(second, /Make the three options/);
  assert.match(second, /`concept\/character`/);

  async function approveVersionOf({ slots }) {
    assert.ok(slots['concept/option-b']);
    assert.equal((await call('/api/art/wood-elves/archer/concept/option-b/approve', { version: 'v001' })).status, 200);
  }
});

test('the reviewer is read-only and its role is written down', async () => {
  const role = await readFile(join(hub, '../.claude/agents/art-reviewer.md'), 'utf8');
  assert.match(role, /^name: art-reviewer$/m);
  assert.match(role, /^tools: Read, Grep, Glob, Bash$/m);
});
