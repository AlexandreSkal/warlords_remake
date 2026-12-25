import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { addFile, approveVersion, artRoute, createArt, linkVersion, listArt, readArt, setStep, updateArt } from '../server/art.js';
import { artSteps } from '../server/art-steps.js';

const unit = { race: 'dwarves', unit: 'dwarf-infantry' };
const png = Buffer.from('89504e470d0a1a0a', 'hex');
const rules = JSON.parse(await readFile(new URL('../../content/art/unit-standard.json', import.meta.url), 'utf8'));
const blueprint = '/Game/Warlords/DwarfInfantry/BP_DwarfInfantryUnit';
const standard = JSON.stringify({ ...rules, art: { [blueprint]: 'dwarves/dwarf-infantry' } });

async function setup(t) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-steps-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const content = join(directory, 'content');
  await mkdir(join(content, 'art'), { recursive: true });
  await writeFile(join(content, 'art/unit-standard.json'), standard);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const add = (key, extra = {}) => {
    const [stage, slot] = key.split('/');
    return addFile({ content, media: join(directory, 'media') }, { ...unit, stage, slot, name: 'a.png', data: png, ...extra });
  };
  const approve = (slot, version) => approveVersion(content, { ...unit, stage: 'concept', slot, version });
  const mark = (step, done = true) => setStep(content, { ...unit, step, done, by: 'claude' });
  const progress = async () => artSteps(content, await readArt(content, unit));
  return { content, add, approve, mark, progress };
}

const states = result => result.steps.map(step => step.state).join(' ');

test('a new unit is at 0 of 10 and is told what the first step needs', async t => {
  const { progress } = await setup(t);
  const result = await progress();
  assert.equal(result.done, 0);
  assert.equal(result.total, 10);
  assert.equal(result.next, 'options');
  assert.deepEqual(result.steps[0].missing, ['concept/option-*: 0 of 3']);
  assert.equal(states(result), 'next todo todo todo todo todo todo todo todo todo');
});

test('an option the owner approved is enough, the others need not be drawn', async t => {
  const { add, approve, mark, progress } = await setup(t);
  await add('concept/option-a');
  await add('concept/option-c');
  await assert.rejects(mark('options'), { status: 409, message: 'Missing: concept/option-*: 2 of 3.' });
  await approve('option-a', 'v001');
  assert.deepEqual((await progress()).steps[0].missing, []);
  await add('concept/option-a');
  assert.deepEqual((await progress()).steps[0].missing, [], 'a newer version does not undo the choice');
  await mark('options');
});

test('steps are done in order and only with what they need', async t => {
  const { add, approve, mark, progress } = await setup(t);
  await assert.rejects(mark('options'), { status: 409, message: 'Missing: concept/option-*: 0 of 3.' });
  for (const name of ['a', 'b', 'c']) await add('concept/option-' + name);
  await assert.rejects(mark('concept'), { status: 409, message: 'Do "Three options" first.' });
  await mark('options');
  await add('concept/character');
  await assert.rejects(mark('concept'), { status: 409, message: 'Missing: concept/character: not approved.' });
  await approve('character', 'v001');
  await mark('concept');
  const result = await progress();
  assert.equal(result.done, 2);
  assert.equal(result.next, 'gear');
  assert.equal(result.steps[1].by, 'claude');
  await assert.rejects(mark('nonsense'), { status: 400 });
});

test('work made before the approved concept does not count, and a new concept sends later steps back', async t => {
  const { content, add, approve, mark, progress } = await setup(t);
  await add('concept/body');
  for (const name of ['a', 'b', 'c']) await add('concept/option-' + name);
  await mark('options');
  await new Promise(done => setTimeout(done, 5));
  await add('concept/character');
  await approve('character', 'v001');
  await mark('concept');
  await assert.rejects(mark('gear'), { message: 'Missing: concept/body: older than the approved concept.' });
  await new Promise(done => setTimeout(done, 5));
  await add('concept/body', { verdict: { result: 'hard_fail', reason: 'cut' } });
  await assert.rejects(mark('gear'), { message: 'Missing: concept/body: older than the approved concept.' });
  await add('concept/body');
  await mark('gear');
  assert.equal((await progress()).done, 3);
  await assert.rejects(mark('gear'), { status: 409, message: '"Body and gear apart" is already done.' });

  await new Promise(done => setTimeout(done, 5));
  await add('concept/character');
  await approve('character', 'v002');
  const result = await progress();
  assert.equal(states(result), 'done done redo todo todo todo todo todo todo todo');
  assert.equal(result.next, 'gear');
  // Linking says the older work still fits the new concept.
  await linkVersion(content, { ...unit, stage: 'concept', slot: 'body', version: 'v003', sources: ['concept/character@v002'] });
  await mark('gear');
  assert.equal((await progress()).done, 3);
});

test('undoing a step undoes the ones after it', async t => {
  const { add, approve, mark, progress } = await setup(t);
  for (const name of ['a', 'b', 'c']) await add('concept/option-' + name);
  await mark('options');
  await add('concept/character');
  await approve('character', 'v001');
  await mark('concept');
  await mark('options', false);
  const result = await progress();
  assert.equal(result.done, 0);
  assert.equal(result.steps[1].state, 'todo');
});

test('the Unreal steps read the audit', async t => {
  const { content, progress } = await setup(t);
  const missing = async () => (await progress()).steps.slice(8).map(step => step.missing[0]);
  assert.deepEqual(await missing(), ['Not in the Unreal audit', 'Not in the Unreal audit']);
  const light = {
    blueprint, name: 'BP_DwarfInfantryUnit', meshes: 4, materials: 1, bones: 30,
    topBone: 'root', triangles: 5000, farVertices: 300, instanced: true, colorTexture: 2048, otherTexture: 1024, versions: 3, movingClips: [],
    walkSpeed: 333, gaits: [{ clip: 'Walk', speed: 77 }, { clip: 'Sprint', speed: 340 }],
  };
  await mkdir(join(content, 'balance/units'), { recursive: true });
  await writeFile(join(content, 'balance/units/dwarf-infantry.json'), JSON.stringify({ stats: { speed: 4 } }));
  await mkdir(join(content, 'mechanics'));
  await writeFile(join(content, 'mechanics/move-speed.json'), JSON.stringify({ tables: [{ id: 'step', rows: [[0, 1200], [1, 900], [2, 800], [3, 700], [4, 600]] }] }));
  const audit = data => writeFile(join(content, 'art/unreal-units.json'), JSON.stringify({ audited: '2026-12-23T00:00:00Z', units: [data] }));
  await audit(light);
  assert.deepEqual(await missing(), [undefined, 'The Unreal audit still has 1 warning']);
  await audit({ ...light, meshes: 1 });
  assert.deepEqual(await missing(), [undefined, 'model/assembled: not made yet']);
});

test('the overview and the routes carry the steps', async t => {
  const { content, add } = await setup(t);
  const [entry] = await listArt(content);
  assert.deepEqual(entry.steps, { done: 0, total: 10, next: 'Three options' });
  const call = async (method, path, input) => {
    const answer = {};
    const handled = await artRoute({ method }, {}, path, new URLSearchParams(), {
      content, media: content, body: async () => input, json: (_, status, data) => Object.assign(answer, { status, data }),
    });
    assert.equal(handled, true);
    return answer;
  };
  assert.equal((await call('GET', '/api/art-steps/dwarves/dwarf-infantry')).data.total, 10);
  assert.equal((await call('GET', '/api/art-steps/dwarves/nobody')).status, 404);
  assert.equal((await call('POST', '/api/art-steps/dwarves/dwarf-infantry', { step: 'options', done: true })).status, 409);
  for (const name of ['a', 'b', 'c']) await add('concept/option-' + name);
  const marked = await call('POST', '/api/art-steps/dwarves/dwarf-infantry', { step: 'options', done: true });
  assert.equal(marked.status, 200);
  assert.equal(marked.data.done, 1);
  assert.equal(marked.data.steps[0].by, 'owner');
});

test('a building follows its own steps, without a body pose or a rig (T173)', async t => {
  const { content, add, approve, mark, progress } = await setup(t);
  await writeFile(join(content, 'art/building-standard.json'),
    await readFile(new URL('../../content/art/building-standard.json', import.meta.url), 'utf8'));
  await updateArt(content, { ...unit, kind: 'building' });
  assert.deepEqual((await progress()).steps.map(step => step.id),
    ['options', 'concept', 'views', 'construction', 'tripo', 'light', 'animation', 'game']);
  for (const name of ['a', 'b', 'c']) await add('concept/option-' + name);
  await mark('options');
  await add('concept/character');
  await approve('character', 'v001');
  await mark('concept');
  await new Promise(done => setTimeout(done, 5));
  await add('views/body');
  const result = await mark('views');
  assert.equal(result.next, 'construction');
  assert.deepEqual(result.steps[3].missing, ['concept/stage-1: not made yet', 'concept/stage-2: not made yet',
    'views/stage-1: not made yet', 'views/stage-2: not made yet']);
  assert.deepEqual((await listArt(content)).map(entry => [entry.kind, entry.steps.total]), [['building', 8]]);
});

test('approving on a card marks the steps that approval completes (T371)', async t => {
  const { content, add } = await setup(t);
  await writeFile(join(content, 'art/building-standard.json'),
    await readFile(new URL('../../content/art/building-standard.json', import.meta.url), 'utf8'));
  await updateArt(content, { ...unit, kind: 'building' });
  const approve = async (key, version = 'v001') => {
    const answer = {};
    await artRoute({ method: 'POST' }, {}, '/api/art/dwarves/dwarf-infantry/' + key + '/approve', new URLSearchParams(), {
      content, media: content, body: async () => ({ version }), json: (_, status, data) => Object.assign(answer, { status, data }) });
    assert.equal(answer.status, 200, answer.data.error);
    return Object.keys(answer.data.steps ?? {});
  };
  await add('concept/option-a');
  assert.deepEqual(await approve('concept/option-a'), ['options']);
  await add('concept/character');
  assert.deepEqual(await approve('concept/character'), ['options', 'concept']);
  await new Promise(done => setTimeout(done, 5));
  for (const key of ['views/body', 'concept/stage-1', 'concept/stage-2', 'views/stage-1', 'views/stage-2', 'model/body', 'model/light', 'model/stage-1',
    'model/stage-2', 'animation/construction', 'model/assembled']) await add(key);
  assert.equal((await approve('concept/stage-1')).length, 2, 'the sides were not approved');
  assert.equal((await approve('views/body')).length, 3, 'the other stages were not approved');
  for (const key of ['concept/stage-2', 'views/stage-1', 'views/stage-2', 'model/body', 'model/stage-1', 'model/stage-2', 'animation/construction', 'model/assembled']) await approve(key);
  await add('animation/construction');
  assert.equal((await approve('model/light')).length, 6, 'a newer animation still waits for the owner');
  const steps = await approve('animation/construction', 'v002');
  assert.deepEqual(steps.slice(-2), ['animation', 'game']);
});
