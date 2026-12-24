import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { artName, artSlug, choicesFor, comparisonUrl, entriesOf, nextPick, picksFrom, racesOf, slotName } from '../public/art-compare.js';
import { loadCatalog } from '../server/catalog.js';

const file = name => ({ name, kind: /\.glb$/.test(name) ? 'model' : /\.mp4$/.test(name) ? 'video' : /\.png$/.test(name) ? 'image' : 'file' });
// 'model/light': [approved, [id, day, files, verdict], ...]
const art = slots => ({ race: 'dwarves', unit: 'dwarf-runner', slots: Object.fromEntries(Object.entries(slots).map(([key, [approved, ...versions]]) =>
  [key, { approved, versions: versions.map(([id, day, files, result = 'pass']) =>
    ({ id, created: '2026-12-' + day + 'T10:00:00.000Z', files: files.map(file), verdict: { result } })) }])) });

const catalog = { races: [{ id: 'dwarves', name: 'Dwarves',
  units: [{ id: 'adsx', name: 'Dwarf Runner', code: 'ADSX', icon: 'icons/units/ADSX.png', portrait: 'sheets/dwarves/dwarf-runner-portrait.png', sheet: 'sheets/dwarves/dwarf-runner.png' },
    { id: 'aeag', name: 'Eagle', code: 'AEAG', icon: 'icons/units/AEAG.png' }],
  buildings: [{ id: 'baar', name: 'Barracks', code: 'BAAR', icon: 'icons/buildings/BAAR.png' }] }] };
const arts = [{ race: 'dwarves', unit: 'dwarf-runner', name: 'Dwarf Runner' }, { race: 'dwarves', unit: 'mole', name: 'Mole' },
  { race: 'moles', unit: 'digger', name: 'Digger' }];

test('races and names join the WBC2 catalog and our art', () => {
  assert.deepEqual(racesOf(catalog, arts), [{ id: 'dwarves', name: 'Dwarves' }, { id: 'moles', name: 'moles' }]);
  assert.deepEqual(entriesOf(catalog, arts, 'dwarves', 'units').map(entry => [entry.id, entry.name, Boolean(entry.art), entry.code ?? null]),
    [['dwarf-runner', 'Dwarf Runner', true, 'ADSX'], ['aeag', 'Eagle', false, 'AEAG'], ['mole', 'Mole', true, null]]);
  assert.deepEqual(entriesOf(catalog, arts, 'dwarves', 'buildings').map(entry => entry.id), ['baar']);
  assert.deepEqual(entriesOf(catalog, arts, 'moles', 'units').map(entry => entry.id), ['digger']);
  assert.deepEqual(entriesOf(catalog, arts, 'nobody', 'units'), []);
});

test('the art of a building leaves the WBC2 level out of the name (T229)', () => {
  const levels = [{}, {}];
  for (const [name, expected] of [['Citadel 1', 'Citadel'], ['Orchold - Level 1', 'Orchold'], ['Undead Palace - Level', 'Undead Palace'],
    ['Summoning Tower (1)', 'Summoning Tower'], ['Eyrie', 'Eyrie']]) assert.equal(artName({ name, levels }), expected);
  assert.equal(artName({ name: 'Walls (2x1 good)', levels: [{}] }), 'Walls (2x1 good)');
  assert.equal(artName({ name: 'Dwarf Runner' }), 'Dwarf Runner');
  assert.equal(artSlug("Chieftain's Hut"), 'chieftain-s-hut');
});

test('the WBC2 reference offers the large portrait and the sheet, or only the icon', () => {
  const [runner, eagle] = entriesOf(catalog, arts, 'dwarves', 'units');
  const large = choicesFor(runner, null, 'wbc2');
  assert.deepEqual(large.choices.map(choice => [choice.ref, choice.url]),
    [['portrait', '/reference-assets/sheets/dwarves/dwarf-runner-portrait.png'], ['sheet', '/reference-assets/sheets/dwarves/dwarf-runner.png']]);
  assert.equal(large.lead.ref, 'portrait');
  assert.deepEqual(choicesFor(eagle, null, 'wbc2').choices.map(choice => choice.url), ['/reference-assets/icons/units/AEAG.png']);
  assert.equal(choicesFor(eagle, null, 'model').lead, null);
});

test('the 3D model opens on the newest whole unit; pictures and failed versions do not lead', () => {
  const runner = art({
    'model/body': ['v001', ['v001', 25, ['sheet.png', 'body.glb']]],
    'model/assembled': ['v001', ['v001', 20, ['front.png', 'tier1.glb', 'in-game.mp4']]],
    'model/light': [null, ['v001', 23, ['sheet.png', 'light-set.glb', 'body-light.glb']], ['v002', 24, ['light-set.glb'], 'hard_fail']],
  });
  const { choices, lead } = choicesFor({}, runner, 'model');
  assert.equal(lead.ref, 'model/light/v001/light-set.glb');
  assert.deepEqual(choices.map(choice => choice.ref), ['model/light/v002/light-set.glb', 'model/light/v001/light-set.glb',
    'model/light/v001/body-light.glb', 'model/assembled/v001/tier1.glb', 'model/body/v001/body.glb']);
  assert.deepEqual(choices.map(choice => choice.label), ['v002 · Failed its own check', 'v001 · light-set', 'v001 · body-light',
    'v001 · Approved', 'v001 · Approved']);
  assert.equal(choicesFor({}, runner, 'in-game').lead.ref, 'model/assembled/v001/in-game.mp4');
});

test('the concept opens on the approved character, and the game picture is not a concept', () => {
  const runner = art({
    'concept/axe': ['v001', ['v001', 25, ['axe.png']]],
    'concept/option-a': ['v001', ['v001', 24, ['sheet.png', 'in-game.png']]],
    'concept/character': ['v001', ['v001', 20, ['front.png']], ['v002', 22, ['front.png', 'in-game.png']]],
    'views/body': [null, ['v001', 21, ['front.png', 'left.png']]],
    'animation/walk': [null, ['v001', 21, ['sheet.png', 'walk.mp4']]],
  });
  const concept = choicesFor({}, runner, 'concept');
  assert.equal(concept.lead.ref, 'concept/character/v001/front.png');
  assert.ok(concept.choices.every(choice => !choice.ref.includes('in-game')));
  assert.equal(choicesFor({}, runner, 'in-game').lead.ref, 'concept/character/v002/in-game.png');
  assert.deepEqual(choicesFor({}, runner, 'views').choices.map(choice => choice.label), ['v001 · front', 'v001 · left']);
  assert.deepEqual(choicesFor({}, runner, 'animation').choices.map(choice => choice.ref), ['animation/walk/v001/walk.mp4']);
});

test('the address keeps up to four items and ignores broken ones', () => {
  const picks = [{ race: 'dwarves', kind: 'units', id: 'dwarf-runner', show: 'wbc2', ref: null },
    { race: 'dwarves', kind: 'units', id: 'dwarf-runner', show: 'model', ref: 'model/light/v001/light set.glb' }];
  const url = comparisonUrl(picks);
  assert.equal(url, '/production/art/compare?item=dwarves/units/dwarf-runner/wbc2&item=dwarves/units/dwarf-runner/model/model/light/v001/light%20set.glb');
  const search = url.slice(url.indexOf('?'));
  assert.deepEqual(picksFrom(search), picks);
  assert.deepEqual(picksFrom('?item=dwarves&item=a/planes/b/model&item=a/units/b/nothing'), []);
  assert.equal(picksFrom('?' + 'item=a/units/b/model&'.repeat(6)).length, 4);
  assert.equal(comparisonUrl([]), '/production/art/compare');
});

test('a new item starts from the last one: the 3D after the WBC2 reference', () => {
  const runner = { race: 'dwarves', kind: 'units', id: 'dwarf-runner', show: 'wbc2', ref: 'sheet' };
  assert.deepEqual(nextPick([runner]), { ...runner, show: 'model', ref: null });
  assert.deepEqual(nextPick([{ ...runner, show: 'concept' }]), { ...runner, show: 'concept', ref: null });
});

test('the catalog links the reference sheets by game code', async () => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-sheets-'));
  try {
    await mkdir(join(root, 'reference-sheets'));
    await writeFile(join(root, 'tech-tree.json'), JSON.stringify([{ race: 'Dwarves', buildings: [] }]));
    await writeFile(join(root, 'units-merged.json'), JSON.stringify([
      { name: 'Dwarf Runner', code: 'ADSX', races: ['Dwarves'] }, { name: 'Eagle', code: 'AEAG', races: ['Dwarves'] }]));
    await writeFile(join(root, 'reference-sheets/index.json'), JSON.stringify([
      { id: 'dwarf-runner', code: 'ADSX', sheet: 'dwarves/dwarf-runner.png', portrait: 'dwarves/dwarf-runner-portrait.png' }]));
    const [runner, eagle] = (await loadCatalog(root, {})).races[0].units;
    assert.equal(runner.sheet, 'sheets/dwarves/dwarf-runner.png');
    assert.equal(runner.portrait, 'sheets/dwarves/dwarf-runner-portrait.png');
    assert.equal(eagle.sheet, undefined);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
});

test('named options show their name, and our buildings can be compared (T173)', () => {
  const citadel = art({
    'concept/option-a': ['v001', ['v001', 24, ['sheet.png', 'in-game.png']]],
    'concept/option-b': [null, ['v001', 24, ['sheet.png']]],
    'concept/axe': [null, ['v001', 24, ['axe.png']]],
  });
  citadel.slots['concept/option-a'].title = 'Barro e Ferro';
  const groups = choicesFor({}, citadel, 'concept').choices.map(choice => choice.group);
  assert.deepEqual(groups, ['A · Barro e Ferro', 'option-b', 'axe']);
  assert.equal(slotName('concept/option-a', { title: 'Barro e Ferro' }), 'A · Barro e Ferro');
  assert.equal(slotName('concept/stage-1', { title: 'Fundação' }), 'Fundação');
  assert.equal(slotName('concept/stage-1', {}), 'stage-1');

  const ours = [...arts, { race: 'dwarves', unit: 'hall', name: 'Hall', kind: 'building', unitId: 'baar' },
    { race: 'dwarves', unit: 'gate', name: 'Gate', kind: 'building' }];
  assert.deepEqual(entriesOf(catalog, ours, 'dwarves', 'buildings').map(entry => [entry.id, Boolean(entry.art), entry.code ?? null]),
    [['hall', true, 'BAAR'], ['gate', true, null]]);
  assert.deepEqual(entriesOf(catalog, ours, 'dwarves', 'units').map(entry => entry.id), ['dwarf-runner', 'aeag', 'mole']);
});

test('the WBC2 reference of a building that grows offers every level (T243)', () => {
  const citadel = { id: 'citadel', name: 'Citadel 1', code: 'BKD0', icon: 'icons/buildings/BKD0.png',
    levels: [1, 2, 3].map(level => ({ level, code: 'BKD' + (level - 1), icon: 'icons/buildings/BKD' + (level - 1) + '.png' })) };
  const { choices, lead } = choicesFor(citadel, null, 'wbc2');
  assert.deepEqual(choices.map(choice => [choice.ref, choice.label, choice.url]), [
    ['level-1', 'Level 1', '/reference-assets/icons/buildings/BKD0.png'],
    ['level-2', 'Level 2', '/reference-assets/icons/buildings/BKD1.png'],
    ['level-3', 'Level 3', '/reference-assets/icons/buildings/BKD2.png']]);
  assert.equal(lead.ref, 'level-1');
});
