// What characters share is made once (T645).
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdir, mkdtemp, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { buildPrompt } from '../server/art-flow.js';
import { artSteps } from '../server/art-steps.js';
import { loadShared, reuseOf } from '../server/shared-parts.js';

const content = fileURLToPath(new URL('../../content', import.meta.url));
const cli = fileURLToPath(new URL('../server/art-cli.js', import.meta.url));
const real = await loadShared(content);
const art = (race, unit, extra = {}) => ({ race, unit, name: unit, slots: {}, ...extra });

async function folder(t, { groups = [], units = [], arts = [] }) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-shared-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const write = async (path, value) => {
    await mkdir(join(root, path, '..'), { recursive: true });
    await writeFile(join(root, path), JSON.stringify(value));
  };
  await write('art/shared-parts.json', { summary: 's', levels: { base: 'Same mesh', motion: 'Same bones' }, rules: [], groups });
  for (const unit of units) await write('balance/units/' + unit.id + '.json', unit);
  for (const item of arts) await write('art/' + item.race + '/' + item.unit + '/art.json', item);
  return root;
}
const horse = { id: 'horse', name: 'Horse', summary: 'One horse.', base: { art: 'north/rider', slot: 'model/horse' },
  uses: [{ unit: 'rider', how: 'base', own: 'fur' }, { unit: 'knight', how: 'base', own: 'plates' }] };
const units = [{ id: 'rider', name: 'Rider', race: 'north', reference: 'ABCX' }, { id: 'knight', name: 'Knight', race: 'south', reference: 'AHDX' },
  { id: 'eagle', name: 'Eagle', race: 'south', races: ['south', 'north'], reference: 'AAEG' }, { id: 'imp', name: 'Imp', race: 'south', reference: 'AAIM' }];

test('a unit is told what it shares, by its name or its WBC2 id', async t => {
  const shared = await loadShared(await folder(t, { groups: [horse], units }));
  for (const item of [art('south', 'knight'), art('south', 'ahdx'), art('south', 'other', { unitId: 'knight' })]) {
    const [line, ...more] = reuseOf(shared, item);
    assert.equal(more.length, 0);
    assert.match(line, /^Horse: same mesh/);
    assert.match(line, /`north\/rider`, `model\/horse`, not made yet/);
    assert.match(line, /plates/);
    assert.match(line, /Rider/);
    assert.doesNotMatch(line, /fur/);
  }
  assert.deepEqual(reuseOf(shared, art('south', 'imp')), []);
  assert.deepEqual(reuseOf(shared, art('ui', 'knight', { kind: 'screen' })), []);
  assert.deepEqual(reuseOf(null, art('south', 'knight')), []);
});

test('the state of the base follows its art', async t => {
  const state = async slot => (await loadShared(await folder(t, { groups: [horse], units,
    arts: [art('north', 'rider', slot ? { slots: { 'model/horse': slot } } : {})] }))).groups[0].base.state;
  assert.equal(await state(null), 'todo');
  assert.equal(await state({ versions: [] }), 'todo');
  assert.equal(await state({ versions: [{ id: 'v001' }], approved: null }), 'made');
  assert.equal(await state({ versions: [{ id: 'v001' }], approved: 'v001' }), 'approved');
});

test('a unit of several civilizations has one art', async t => {
  const shared = await loadShared(await folder(t, { units, arts: [art('north', 'aaeg', { unitId: 'aaeg' })] }));
  assert.deepEqual(shared.same, [{ unit: 'eagle', name: 'Eagle', race: 'south', races: ['south', 'north'], art: 'north/aaeg' }]);
  assert.match(reuseOf(shared, art('north', 'aaeg'))[0], /This art serves them all/);
  assert.match(reuseOf(shared, art('south', 'eagle'))[0], /do not make another.*`north\/aaeg`/);
  assert.deepEqual(shared.own.map(({ unit }) => unit), ['imp', 'knight', 'rider']);
});

test('content without the file still has its steps', async t => {
  const root = await folder(t, {});
  await rm(join(root, 'art/shared-parts.json'));
  assert.equal(await loadShared(root), null);
});

test('the list names only units that exist, once a group, and explains each', async () => {
  const known = new Set((await readdir(join(content, 'balance/units'))).map(file => file.replace('.json', '')));
  const file = JSON.parse(await readFile(join(content, 'art/shared-parts.json'), 'utf8'));
  assert.equal(new Set(file.groups.map(({ id }) => id)).size, file.groups.length);
  for (const group of file.groups) {
    const names = group.uses.map(use => use.unit ?? use.building);
    assert.equal(new Set(names).size, names.length, group.id);
    for (const use of group.uses) {
      assert.ok(use.building ? /^b[a-z0-9]{3}$/.test(use.building) && use.name : known.has(use.unit), group.id + ': ' + (use.unit ?? use.building));
      assert.ok(Object.hasOwn(file.levels, use.how) && use.own, group.id);
    }
    if (group.base) assert.match(group.base.art + ' ' + group.base.slot, /^[a-z-]+\/[a-z0-9-]+ (model|rig)\/[a-z0-9-]+$/);
  }
});

test('every unit of the balance is in one of the three lists', async () => {
  const listed = new Set([...real.groups.flatMap(group => group.uses.map(use => use.unit)), ...real.same.map(({ unit }) => unit), ...real.own.map(({ unit }) => unit)]);
  for (const file of await readdir(join(content, 'balance/units'))) assert.ok(listed.has(file.replace('.json', '')), file);
});

test('riders of any civilization, buildings and the prompts of the Hub get the note', async () => {
  for (const [race, unit] of [['humans', 'knight'], ['dark-elves', 'dark-rider'], ['wood-elves', 'awcx']]) {
    assert.match(reuseOf(real, art(race, unit)).join('\n'), /^Horse: /m, unit);
  }
  const eyrie = art('orcs', 'eyrie', { kind: 'building', unitId: 'bae0' });
  assert.match(reuseOf(real, eyrie)[0], /`dwarves\/eyrie`/);
  assert.match((await artSteps(content, eyrie)).reuse[0], /Eyrie/);
  const { reuse } = await artSteps(content, art('humans', 'knight'));
  for (const stage of ['options', 'views', 'model', 'rig', 'animation']) assert.match(buildPrompt(art('humans', 'knight'), { stage, reuse }), /Horse: /, stage);
  assert.doesNotMatch(buildPrompt(art('humans', 'knight'), { slot: 'voice/lines', note: 'x', reuse }), /Horse: /);
  assert.match(execFileSync('node', [cli, 'step', 'humans', 'knight'], { encoding: 'utf8' }), /^REUSE Horse: /m);
});
