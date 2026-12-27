import assert from 'node:assert/strict';
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { approveVersion, createArt, readArt, requestVersion } from '../server/art.js';
import { createVoices, lineName } from '../server/voice.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const lord = { race: 'dwarves', unit: 'dwarf-lord' };

async function setup(t, python = join(hub, 'e2e/fake-voice.cjs')) {
  const root = await mkdtemp(join(tmpdir(), 'hub-voice-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const content = join(root, 'content');
  const media = join(root, 'media');
  const reference = join(root, 'reference');
  await mkdir(join(content, 'voice'), { recursive: true });
  await mkdir(join(reference, 'sounds/speech'), { recursive: true });
  await cp(join(hub, '../content/voice/recipe.json'), join(content, 'voice/recipe.json'));
  const files = ['ADGXSelect1.wav', 'ADGXSelect2.wav', 'ADGXOrder1.wav', 'ADGXReady.wav', 'ADGXConversion.wav'];
  for (const file of files) await writeFile(join(reference, 'sounds/speech', file), file);
  await writeFile(join(reference, 'sounds.json'), JSON.stringify({ units: { ADGX: {
    select: files.slice(0, 2), order: [files[2]], ready: [files[3]], deathblow: ['ADGXDeathblow.wav'], other: [files[4]] }, ADHX: { select: ['ADHXSelect1.wav'], order: ['ADHXOrder1.wav'] } }, buildings: {} }));
  await writeFile(join(reference, 'units-merged.json'), JSON.stringify([{ name: 'Dwarf Lord', code: 'ADGX', races: ['Dwarves'] }]));
  await writeFile(join(reference, 'tech-tree.json'), JSON.stringify([{ race: 'Dwarves', buildings: [] }]));
  await createArt(content, { ...lord, name: 'Dwarf Lord' });
  await createArt(content, { race: 'dwarves', unit: 'mule', name: 'Mule' });
  await createArt(content, { race: 'dwarves', unit: 'hall', name: 'Hall', kind: 'building' });
  return { content, media, voices: createVoices({ content, media, reference, python, script: 'reshape_original.py' }) };
}

test('a line is named by what it is for', () => {
  assert.deepEqual(['ADGXSelect1.wav', 'ADGXReady.wav', 'AAHXCantBuild.wav', 'AAHXSpell2.wav'].map(lineName),
    ['select-1', 'ready', 'cant-build', 'spell-2']);
});

test('the voice of a unit is one version with every WBC2 line beside its original', async t => {
  const { content, media, voices } = await setup(t);
  assert.deepEqual(await voices.stateOf(await readArt(content, lord)), { lines: 6, state: 'todo' }); // one was not extracted
  await voices.make(lord);
  const art = await readArt(content, lord);
  const slot = art.slots['voice/lines'];
  assert.deepEqual(slot.versions[0].files.map(file => file.name), ['select-1', 'select-2', 'order-1', 'ready', 'conversion']
    .flatMap(name => [name + '.wav', name + '-original.wav']));
  assert.equal(slot.status, 'review');
  assert.equal(slot.versions[0].tool.recipe, 'D');
  assert.equal(await readFile(join(media, 'art/dwarves/dwarf-lord/voice/lines/v001/ready.wav'), 'utf8'), 'ADGXReady.wav');
  assert.equal((await voices.stateOf(art)).state, 'review');
  await assert.rejects(voices.make(lord), { status: 409 });
  await approveVersion(content, { ...lord, stage: 'voice', slot: 'lines', version: 'v001' });
  assert.equal((await voices.stateOf(await readArt(content, lord))).state, 'done');
});

test('a hero, whom the catalog does not list, is known by his code', async t => {
  const { content, voices } = await setup(t);
  const hero = { race: 'dwarves', unit: 'dwarf-hero' };
  await createArt(content, { ...hero, name: 'Dwarf Hero', unitId: 'adhx' });
  assert.deepEqual(await voices.stateOf(await readArt(content, hero)), { lines: 2, state: 'todo' });
});

test('the page can say what each WBC2 line says', async t => {
  const { content, voices } = await setup(t);
  assert.deepEqual(await voices.textsOf(await readArt(content, lord)), {}); // nothing written down yet
  await writeFile(join(content, 'voice/wbc2-lines.json'), JSON.stringify({
    'ADGXSelect1.wav': 'Aye, lad?', 'ADGXReady.wav': 'Room for an old dwarf?', 'ADGXOrder1.wav': '', 'AAHXSelect2.wav': 'Of another unit' }));
  assert.deepEqual(await voices.textsOf(await readArt(content, lord)), { 'select-1': 'Aye, lad?', ready: 'Room for an old dwarf?' });
  assert.deepEqual(await voices.textsOf(await readArt(content, { race: 'dwarves', unit: 'hall' })), {});
});

test('two presses make one voice, and a new recipe may make another', async t => {
  const { content, voices } = await setup(t);
  const answers = await Promise.allSettled([voices.make(lord), voices.make(lord)]);
  assert.deepEqual(answers.map(answer => answer.status), ['fulfilled', 'rejected']);
  const path = join(content, 'voice/recipe.json');
  await writeFile(path, JSON.stringify({ ...JSON.parse(await readFile(path, 'utf8')), id: 'G' }));
  assert.equal((await voices.stateOf(await readArt(content, lord))).state, 'todo');
  await voices.make(lord);
  assert.equal((await readArt(content, lord)).slots['voice/lines'].versions.length, 2);
});

test('a unit without lines and a building have no voice step; a request waits for the new version', async t => {
  const { content, voices } = await setup(t);
  for (const unit of ['mule', 'hall']) {
    assert.equal(await voices.stateOf(await readArt(content, { race: 'dwarves', unit })), null);
    await assert.rejects(voices.make({ race: 'dwarves', unit }), { status: 409 });
  }
  await assert.rejects(voices.make({ race: 'dwarves', unit: 'nobody' }), { status: 404 });
  await voices.make(lord);
  await requestVersion(content, { ...lord, stage: 'voice', slot: 'lines', note: 'Lower' });
  assert.equal((await voices.stateOf(await readArt(content, lord))).state, 'retake');
});

test('nothing is written when the voice tool fails', async t => {
  const { content, voices } = await setup(t, '/bin/false');
  await assert.rejects(voices.make(lord), { status: 503 });
  assert.deepEqual((await readArt(content, lord)).slots, {});
});
