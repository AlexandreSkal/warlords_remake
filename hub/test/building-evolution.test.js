import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import sharp from 'sharp';
import { addFile, approveVersion, createArt } from '../server/art.js';
import { buildingEvolution } from '../server/building-evolution.js';
import { createUpgrades } from '../server/upgrades.js';

const dot = () => sharp({ create: { width: 300, height: 300, channels: 3, background: 'red' } }).png().toBuffer();

async function setup(t) {
  const root = await mkdtemp(join(tmpdir(), 'hub-evolution-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const [content, media, reference] = ['content', 'media', 'reference'].map(name => join(root, name));
  await mkdir(reference, { recursive: true });
  await writeFile(join(reference, 'upgrades.json'), JSON.stringify([
    { race: 'dwarves', code: 'BKD1', name: 'Citadel Level 2', building: 'BKD0', number: 2, drawing: 'BKD1', icon: 'icons/upgrades/dwarves/BKD1.png' },
    { race: 'dwarves', code: 'PTRA', name: 'Trade', building: 'BPTP', number: null, drawing: 'PTRA', icon: 'icons/upgrades/dwarves/PTRA.png' }]));
  await mkdir(join(content, 'art/dwarves'), { recursive: true });
  await writeFile(join(content, 'art/dwarves/style.json'), JSON.stringify({ gameStyle: 'clay', buildingStyles: [
    { id: 'granite', name: 'Granite', summary: 'Stone.' }, { id: 'clay', name: 'Clay', summary: 'Clay.' }] }));
  const picture = async (unit, slot, name) => {
    const [stage, key] = slot.split('/');
    await addFile({ content, media }, { race: 'dwarves', unit, stage, slot: key, name, data: [await dot()], author: 'agent' });
  };
  return { content, picture, upgrades: createUpgrades({ content, media, reference }) };
}

test('a building shows our picture of each level in every style, the one of the match first, and its upgrades', async t => {
  const { content, picture, upgrades } = await setup(t);
  await createArt(content, { race: 'dwarves', unit: 'citadel', name: 'Citadel', kind: 'building', unitId: 'bkd0', style: 'granite' });
  await createArt(content, { race: 'dwarves', unit: 'citadel-clay', name: 'Citadel', kind: 'building', unitId: 'bkd0', style: 'clay' });
  await picture('citadel', 'concept/character', 'sheet.png');
  await picture('citadel', 'concept/level-2', 'sheet.png');
  await picture('citadel-clay', 'concept/character', 'sheet.png');
  await picture('citadel-clay', 'model/assembled', 'in-game.png');
  await approveVersion(content, { race: 'dwarves', unit: 'citadel-clay', stage: 'model', slot: 'assembled', version: 'v001' });

  const { buildings } = await buildingEvolution({ content, upgrades }, 'dwarves');
  const { ours, upgrades: sold } = buildings.bkd0;
  assert.deepEqual(ours.map(({ unit, styleName }) => [unit, styleName]), [['citadel-clay', 'Clay'], ['citadel', 'Granite']]);
  assert.deepEqual(ours[0].levels.map(({ level, image, approved }) => [level, image, approved]),
    [[1, '/art-media/dwarves/citadel-clay/model/assembled/v001/in-game.png', true]]); // the game before the concept
  assert.deepEqual(ours[1].levels.map(({ level, image, approved }) => [level, image, approved]), [
    [1, '/art-media/dwarves/citadel/concept/character/v001/sheet.png', false],
    [2, '/art-media/dwarves/citadel/concept/level-2/v001/sheet.png', false]]);
  assert.match(ours[0].levels[0].sha, /^[0-9a-f]{64}$/);
  assert.deepEqual(sold.map(({ name, original, image }) => [name, original, image]), [['Citadel Level 2', '/reference-assets/icons/upgrades/dwarves/BKD1.png', null]]);
  // Without art of ours the WBC2 upgrades are there already.
  assert.deepEqual([buildings.bptp.ours, buildings.bptp.upgrades.map(item => item.name)], [[], ['Trade']]);
});

test('a race without art or upgrades has no evolution', async t => {
  const { content, upgrades } = await setup(t);
  assert.deepEqual(await buildingEvolution({ content, upgrades }, 'orcs'), { buildings: {} });
});
