import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { versionName } from '../public/art-compare.js';
import { addFile, approveVersion, createArt, deleteArt, linkVersion, readArt, validateArt } from '../server/art.js';
import { assignCodes } from '../server/version-codes.js';

const unit = { race: 'dwarves', unit: 'smith' };

async function setup(t) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-codes-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const roots = { content: join(directory, 'content'), media: join(directory, 'media') };
  await createArt(roots.content, { ...unit, name: 'Smith' });
  const add = async (key, sources, basedOn) => {
    const [stage, slot] = key.split('/');
    const art = await addFile(roots, { ...unit, stage, slot, name: 'a.png', data: Buffer.from('x'), sources, basedOn });
    return art.slots[key].versions.at(-1).code;
  };
  return { ...roots, roots, add };
}

test('concepts are counted per option: the final concept goes on from the option it came from', async t => {
  const { add } = await setup(t);
  assert.equal(await add('concept/option-a'), 'VA01');
  assert.equal(await add('concept/option-b'), 'VB01');
  assert.equal(await add('concept/character', ['concept/option-a@v001']), 'VA02');
  assert.equal(await add('concept/option-a', undefined, 'v001'), 'VA03');
  assert.equal(await add('concept/option-b1', ['concept/option-b@v001']), 'VB02');
  assert.equal(await add('concept/character', undefined, 'v001'), 'VA04');
});

test('every other item counts for itself and keeps the letter of the concept', async t => {
  const { add } = await setup(t);
  await add('concept/option-a');
  await add('concept/option-b');
  await add('concept/character', ['concept/option-b@v001']);
  assert.equal(await add('concept/body', ['concept/character@v001']), 'VB01');
  assert.equal(await add('concept/hammer', ['concept/option-a@v001']), 'VA01');
  assert.equal(await add('views/body', ['concept/body@v001']), 'VB01');
  assert.equal(await add('views/body', undefined, 'v001'), 'VB02');
  // What it was made from now wins over the version it replaces.
  assert.equal(await add('views/body', ['concept/option-a@v001'], 'v002'), 'VA01');
});

test('a version from no option has no code until it is linked to one', async t => {
  const { add, content } = await setup(t);
  await add('concept/option-a');
  assert.equal(await add('concept/axe'), undefined);
  const art = await linkVersion(content, { ...unit, stage: 'concept', slot: 'axe', version: 'v001', sources: ['concept/option-a@v001'] });
  assert.equal(art.slots['concept/axe'].versions[0].code, 'VA01');
  assert.equal(versionName(art.slots['concept/axe'].versions[0]), 'VA01');
  assert.equal(versionName({ id: 'v001' }), 'v001');
});

test('a code never changes when another version is deleted or linked again', async t => {
  const { add, roots, content } = await setup(t);
  await add('concept/option-a');
  await add('concept/option-b');
  await add('concept/option-a');
  await add('concept/option-a');
  await deleteArt(roots, { ...unit, stage: 'concept', slot: 'option-a', version: 'v002' });
  assert.equal(await add('concept/option-a'), 'VA04');
  await add('concept/body', ['concept/option-a@v001']);
  await linkVersion(content, { ...unit, stage: 'concept', slot: 'body', version: 'v001', sources: ['concept/option-b@v001'] });
  const art = await readArt(content, unit);
  assert.deepEqual(art.slots['concept/option-a'].versions.map(version => version.code), ['VA01', 'VA03', 'VA04']);
  assert.equal(art.slots['concept/body'].versions[0].code, 'VA01');
});

test('old manifests get their codes in the order the versions were made', () => {
  const version = (id, created, extra = {}) => ({ id, created, files: [], basedOn: null, ...extra });
  const art = { slots: {
    'views/body': { versions: [version('v001', '2026-01-05', { sources: ['concept/character@v002'] })] },
    'concept/character': { versions: [version('v001', '2026-01-01'), version('v002', '2026-01-03', { basedOn: 'v001', sources: ['concept/option-a@v001'] })] },
    'concept/option-a': { versions: [version('v001', '2026-01-02'), version('v002', '2026-01-04', { basedOn: 'v001' })] },
  } };
  assert.equal(assignCodes(art), 4);
  assert.equal(assignCodes(art), 0);
  assert.deepEqual(Object.values(art.slots).map(slot => slot.versions.map(entry => entry.code)),
    [['VA01'], [undefined, 'VA02'], ['VA01', 'VA03']]);
});

test('the validator refuses a malformed or repeated code', async t => {
  const { add, content } = await setup(t);
  await add('concept/option-a');
  await add('concept/character', ['concept/option-a@v001']);
  const art = await approveVersion(content, { ...unit, stage: 'concept', slot: 'character', version: 'v001' });
  assert.deepEqual(validateArt(art), []);
  art.slots['concept/character'].versions[0].code = 'VA01';
  assert.match(validateArt(art).join(), /VA01 is used twice/);
  art.slots['concept/character'].versions[0].code = 'latest';
  assert.match(validateArt(art).join(), /invalid code/);
});
