import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import sharp from 'sharp';
import { approveVersion, createArt, readArt, requestVersion } from '../server/art.js';
import { buildPrompt } from '../server/art-flow.js';
import { buildUpgradesPrompt, createUpgrades, drawCard, upgradeId, upgradeRule } from '../server/upgrades.js';

const row = (race, code, name, building, number, drawing) => ({ race, code, name, building, number, drawing, icon: 'icons/upgrades/' + race + '/' + code + '.png' });
const rows = [
  row('dwarves', 'BKD1', 'Citadel Level 2', 'BKD0', 2, 'BKD1'), row('dwarves', 'BKD2', 'Citadel Level 3', 'BKD0', 3, 'BKD1'),
  row('dwarves', 'PMO0', 'Morale (I)', 'BPBR', 1, 'PMO0'), row('dwarves', 'PMO1', 'Morale (II)', 'BPBR', 2, 'PMO0'), row('dwarves', 'PDRU', 'Dwarven Brew', 'BPBR', null, 'PDRU'),
  row('orcs', 'PMO0', 'Morale (I)', 'BPOO', 1, 'PMO0'),
];
const brewery = { race: 'dwarves', unit: 'brewery' };
const square = (colour, width = 512, height = width) => sharp({ create: { width, height, channels: 3, background: colour } }).png().toBuffer();

async function setup(t) {
  const root = await mkdtemp(join(tmpdir(), 'hub-upgrades-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const [content, media, reference] = ['content', 'media', 'reference'].map(name => join(root, name));
  await mkdir(reference, { recursive: true });
  await writeFile(join(reference, 'upgrades.json'), JSON.stringify(rows));
  await mkdir(join(content, 'balance/buildings'), { recursive: true });
  await writeFile(join(content, 'balance/buildings/dwarves.json'), JSON.stringify({ race: 'dwarves', buildings: [
    { id: 'brewery', code: 'BPBR', researches: [{ id: 'dwarven-brew', name: 'Dwarven Brew', code: 'PDRU', effect: 'Drunk.' }] },
    { id: 'citadel', code: 'BKD0', levels: [{ level: 1, code: 'BKD0' }, { level: 2, code: 'BKD1' }, { level: 3, code: 'BKD2' }] }] }));
  await createArt(content, { ...brewery, name: 'Brewery', kind: 'building', unitId: 'bpbr' });
  const upgrades = createUpgrades({ content, media, reference });
  const state = async target => upgrades.stateOf(await readArt(content, target));
  const game = (id, race = 'dwarves') => readFile(join(content, 'ui/pictures', race, id + '.png'));
  return { content, upgrades, state, game };
}

test('names become the ids of the balance', () => {
  assert.deepEqual(['Weaponsmith (II)', 'Palace Messenger', "Hero's Call", 'Eyrie Level 3', 'Loot (IX)'].map(upgradeId), ['weaponsmith-2', 'palace-messenger', 'heros-call', 'eyrie-level-3', 'loot-9']);
});

test('a building knows its upgrades; one drawing serves all its steps and is in the game at once', async t => {
  const { content, upgrades, state, game } = await setup(t);
  const before = await state(brewery);
  assert.deepEqual([before.state, before.made, before.total], ['todo', 0, 3]);
  assert.deepEqual(before.items.map(item => [item.slot, item.id, item.number]), [['upgrade/morale-1', 'morale-1', 1], ['upgrade/morale-2', 'morale-2', 2], ['upgrade/dwarven-brew', 'dwarven-brew', null]]);
  assert.equal(before.items[2].effect, 'Drunk.');
  assert.equal(before.items[0].original, '/reference-assets/icons/upgrades/dwarves/PMO0.png');

  const done = await upgrades.add({ ...brewery, slot: 'morale-2', drawing: await square('red') });
  assert.deepEqual(done.map(entry => entry.slot), ['upgrade/morale-1', 'upgrade/morale-2']);
  assert.notDeepEqual(await game('morale-1'), await game('morale-2')); // the number
  const half = await state(brewery);
  assert.deepEqual([half.state, half.made, half.items[1].image], ['todo', 2, '/art-media/dwarves/brewery/upgrade/morale-2/v001/card.png']);
  const { status, approved, versions } = (await readArt(content, brewery)).slots['upgrade/morale-1'];
  assert.deepEqual([status, approved, versions[0].files.map(file => file.name)], ['review', null, ['card.png', 'drawing.webp']]);
  await upgrades.add({ ...brewery, slot: 'dwarven-brew', drawing: await square('green') });
  assert.equal((await state(brewery)).state, 'done');
});

test('another one is asked for, made, and the old one can come back', async t => {
  const { content, upgrades, state, game } = await setup(t);
  await upgrades.add({ ...brewery, slot: 'dwarven-brew', drawing: await square('red') });
  const old = await game('dwarven-brew');
  await requestVersion(content, { ...brewery, stage: 'upgrade', slot: 'dwarven-brew', note: 'Less red' });
  assert.equal((await state(brewery)).items[2].state, 'retake');
  assert.deepEqual(await game('dwarven-brew'), old);
  await upgrades.add({ ...brewery, slot: 'dwarven-brew', drawing: await square('blue') });
  assert.notDeepEqual(await game('dwarven-brew'), old);
  assert.equal((await state(brewery)).items[2].version, 'v002');
  await approveVersion(content, { ...brewery, stage: 'upgrade', slot: 'dwarven-brew', version: 'v001' });
  assert.deepEqual(await game('dwarven-brew'), old);
});

test('the next levels of a building are named after it, only in the style of the match', async t => {
  const { content, upgrades, state, game } = await setup(t);
  await writeFile(join(content, 'art/dwarves/style.json'), JSON.stringify({ gameStyle: 'clay', buildingStyles: [{ id: 'granite', name: 'Granite', summary: 'x' }, { id: 'clay', name: 'Clay', summary: 'x' }] }));
  await createArt(content, { race: 'dwarves', unit: 'citadel', name: 'Citadel', kind: 'building', unitId: 'bkd0', style: 'granite' });
  await createArt(content, { race: 'dwarves', unit: 'citadel-clay', name: 'Citadel', kind: 'building', unitId: 'bkd0', style: 'clay' });
  assert.equal(await state({ race: 'dwarves', unit: 'citadel' }), null);
  await assert.rejects(upgrades.add({ race: 'dwarves', unit: 'citadel', slot: 'to-level-2', drawing: await square('red') }), { status: 409 });
  const own = { race: 'dwarves', unit: 'citadel-clay' };
  assert.deepEqual((await state(own)).items.map(item => [item.slot, item.id]), [['upgrade/to-level-2', 'citadel-level-2'], ['upgrade/to-level-3', 'citadel-level-3']]);
  await upgrades.add({ ...own, slot: 'to-level-2', drawing: await square('red') });
  assert.ok((await game('citadel-level-3')).length);
  const { races } = await upgrades.overview();
  assert.deepEqual(races.map(({ id, made, total }) => [id, made, total]), [['dwarves', 2, 5], ['orcs', 0, 1]]);
  assert.equal(races[0].buildings[0].unit, 'citadel-clay');
  assert.deepEqual([races[1].buildings[0].unit, races[1].buildings[0].items[0].state], [null, 'todo']);
});

test('a step can have a drawing of its own, and the others keep theirs', async t => {
  const { upgrades, state, game } = await setup(t);
  await upgrades.add({ ...brewery, slot: 'morale-1', drawing: await square('red') });
  const first = await game('morale-1');
  const done = await upgrades.add({ ...brewery, slot: 'morale-2', drawing: await square('blue'), only: true });
  assert.deepEqual(done.map(entry => entry.slot), ['upgrade/morale-2']);
  assert.deepEqual(await game('morale-1'), first);
  assert.deepEqual((await state(brewery)).items.slice(0, 2).map(item => item.version), ['v001', 'v002']);
});

test('it refuses what is no upgrade and no square picture; other art and a Hub without the reference have none', async t => {
  const { content, upgrades, state } = await setup(t);
  await assert.rejects(upgrades.add({ ...brewery, slot: 'mithril', drawing: await square('red') }), { status: 404 });
  await assert.rejects(upgrades.add({ ...brewery, slot: 'morale-1', drawing: await square('red', 512, 300) }), { status: 400 });
  await assert.rejects(upgrades.add({ ...brewery, slot: 'morale-1', drawing: await square('red', 90) }), { status: 400 });
  await assert.rejects(upgrades.add({ ...brewery, slot: 'morale-1', drawing: Buffer.from('x') }), { status: 400 });
  await createArt(content, { race: 'dwarves', unit: 'adix', name: 'Dwarf Infantry' });
  assert.equal(await state({ race: 'dwarves', unit: 'adix' }), null);
  assert.equal(await createUpgrades({ content, media: content, reference: join(content, 'none') }).stateOf(await readArt(content, brewery)), null);
});

test('a card is 256 px, with the number high on the left', async () => {
  const drawing = await square('red', 1024);
  const pixels = async number => sharp(await drawCard(drawing, number)).raw().toBuffer({ resolveWithObject: true });
  const [plain, two] = [await pixels(null), await pixels(2)];
  assert.deepEqual([two.info.width, two.info.height, two.info.channels], [256, 256, 3]);
  const at = ({ data }, x, y) => [...data.subarray((y * 256 + x) * 3, (y * 256 + x) * 3 + 3)];
  assert.deepEqual(at(two, 209, 209), at(plain, 209, 209));
  assert.notDeepEqual(at(two, 41, 20), at(plain, 41, 20));
});

test('the chats are told how: the missing ones, one again, or along with the concept', async t => {
  const { content, state } = await setup(t);
  const art = await readArt(content, brewery);
  const all = buildUpgradesPrompt(art, await state(brewery), 'Warm light');
  assert.match(all, /^Brewery \(dwarves\), pictures of its upgrades/);
  assert.match(all, /Morale \(II\) \(`upgrade\/morale-2`\)/);
  assert.match(all, /upgrade-cli\.js list dwarves brewery/);
  assert.match(all, /Warm light/);
  assert.match(buildPrompt(art, { slot: 'upgrade/morale-1', version: 'v001', note: 'Redder', upgrades: upgradeRule(art) }), /WBC2 picture, except where the owner's note/);
});

// Pictures as WBC2 has them: 90 px, a number low on the right, and another frame in each race.
const icon = async (reference, race, code, shape, frame, number = '') => {
  await mkdir(join(reference, 'icons/upgrades', race), { recursive: true });
  const body = '<svg xmlns="http://www.w3.org/2000/svg" width="90" height="90"><rect width="90" height="90" fill="#345"/>' + shape
    + '<rect x="2" y="2" width="86" height="86" fill="none" stroke="' + frame + '" stroke-width="4"/>' + (number ? '<circle cx="72" cy="72" r="14" fill="' + number + '"/>' : '') + '</svg>';
  await writeFile(join(reference, 'icons/upgrades', race, code + '.png'), await sharp(Buffer.from(body)).png().toBuffer());
};
const banner = '<path d="M20 15 L60 25 L50 60 L15 50 Z" fill="#e33"/>';
const cup = '<circle cx="30" cy="40" r="17" fill="#fd3"/>';

test('a drawing in the library serves every race with the same WBC2 picture, with or without art (T625)', async t => {
  const { content, upgrades, game } = await setup(t);
  const reference = join(content, '../reference');
  await icon(reference, 'dwarves', 'PMO0', banner, '#000', '#fff');
  await icon(reference, 'dwarves', 'PDRU', cup, '#000');
  await icon(reference, 'dwarves', 'BKD1', cup + banner, '#000');
  await icon(reference, 'orcs', 'PMO0', banner, '#520', '#eee');
  const placed = await upgrades.share({ race: 'orcs', code: 'PMO0', drawing: await square('red', 1024), title: 'Banner' });
  assert.deepEqual(placed.map(({ race, id }) => race + '/' + id), ['dwarves/morale-1', 'dwarves/morale-2', 'orcs/morale-1']);
  const [dwarves, orcs] = (await upgrades.overview()).races;
  assert.deepEqual([orcs.made, orcs.total, orcs.buildings[0].items[0].state, orcs.buildings[0].items[0].image], [1, 1, 'done', '/ui-pictures/orcs/morale-1.png']);
  assert.equal(dwarves.made, 2);
  assert.notDeepEqual(await game('morale-1'), await game('morale-2')); // the number
  // A drawing of its own wins and is not written over.
  await upgrades.add({ ...brewery, slot: 'morale-1', drawing: await square('blue') });
  const own = await game('morale-1');
  await upgrades.share({ race: 'orcs', code: 'PMO0', drawing: await square('green', 1024), title: 'Banner' });
  assert.deepEqual(await game('morale-1'), own);
  assert.equal((await upgrades.overview()).races[0].buildings[1].items[0].version, 'v001');
});

test('a drawing one race has already goes to the others, or only to some (T625)', async t => {
  const { content, upgrades, game } = await setup(t);
  const reference = join(content, '../reference');
  for (const code of ['PMO0', 'PDRU', 'BKD1']) await icon(reference, 'dwarves', code, code === 'PMO0' ? banner : cup, '#000');
  await icon(reference, 'orcs', 'PMO0', banner, '#520');
  await upgrades.add({ ...brewery, slot: 'morale-1', drawing: await square('red') });
  const from = 'dwarves/brewery/upgrade/morale-1';
  assert.deepEqual((await upgrades.share({ race: 'dwarves', code: 'PMO0', from, title: 'Banner', races: ['orcs'] })).map(({ race, id }) => race + '/' + id), ['orcs/morale-1']);
  assert.ok((await game('morale-1', 'orcs')).length);
  await assert.rejects(upgrades.share({ race: 'orcs', code: 'NONE', from }), { status: 404 });
  await assert.rejects(upgrades.share({ race: 'dwarves', code: 'PMO0', from: 'dwarves/brewery/upgrade/none' }), { status: 404 });
});
