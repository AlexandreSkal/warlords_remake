import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadAoe2, loadAoe2Ui } from '../server/aoe2.js';

const notes = fileURLToPath(new URL('../../reverse-engineering/notes/aoe2-ui.json', import.meta.url));
const wbc2Notes = fileURLToPath(new URL('../../reverse-engineering/notes/wbc2-ui.json', import.meta.url));

async function withReference(files, run) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-aoe2-'));
  try {
    for (const [path, data] of Object.entries(files)) {
      await mkdir(join(root, path, '..'), { recursive: true });
      await writeFile(join(root, path), data);
    }
    return await run(root);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
}

const archer = { id: 4, name: 'Archer', class: 'Archer', age: 'Feudal Age', hp: 30, icon: 'icons/units/17.png' };

test('AoE2 sections read the extracted rows and turn icons into asset URLs', async () => {
  const result = await withReference({
    'aoe2/units.json': JSON.stringify([archer, { id: 5, name: 'Odd', icon: '../units.json' }]),
    'aoe2/icons/units/17.png': 'png',
    'aoe2/index.json': JSON.stringify({ build: '1', counts: { units: 2 } }),
  }, reference => loadAoe2(reference, 'units'));
  assert.equal(result.missing, false);
  assert.equal(result.rows[0].name, 'Archer');
  assert.equal(result.rows[0].icon, '/reference-assets/aoe2/icons/units/17.png');
  assert.equal(result.rows[1].icon, null);
  assert.deepEqual(result.manifest, { build: '1', counts: { units: 2 } });
});

test('a missing AoE2 extraction gives empty rows and missing true', async () => {
  const result = await withReference({}, reference => loadAoe2(reference, 'techs'));
  assert.deepEqual(result, { rows: [], missing: true, manifest: null });
  await assert.rejects(withReference({}, reference => loadAoe2(reference, 'secrets')), /Unknown AoE2 section/);
});

test('the AoE2 UI keeps its regions without images and pairs them with WBC2 regions', async () => {
  const empty = await withReference({}, reference => loadAoe2Ui(notes, wbc2Notes, reference));
  assert.equal(empty.missing, true);
  assert.deepEqual(empty.screen, { width: 3840, height: 2160 });
  const hud = empty.screens.find(screen => screen.id === 'hud');
  assert.equal(hud.image, null);
  assert.deepEqual(hud.regions.find(region => region.id === 'commands').box, [45, 1836, 456, 268]);
  const minimap = empty.compare.find(row => row.topic === 'Minimap');
  assert.deepEqual(minimap.aoe2, { label: 'Minimap', box: [3091, 1762, 720, 398] });
  assert.deepEqual(minimap.wbc2, { label: 'Minimap', box: [132, 624, 128, 128], screen: 'hud-hero' });
  assert.equal(empty.compare.find(row => row.topic === 'Idle workers').wbc2, null);
  assert.equal(empty.wbc2.image, null);
  assert.ok(empty.captures.length > 3);

  const found = await withReference({ 'aoe2/ui/hud.png': 'png', 'aoe2/ui/map-panel.png': 'png', 'ui/hud-hero.png': 'png' },
    reference => loadAoe2Ui(notes, wbc2Notes, reference));
  assert.equal(found.missing, false);
  const shown = found.screens.find(screen => screen.id === 'hud');
  assert.equal(shown.image, '/reference-assets/aoe2/ui/hud.png');
  assert.deepEqual(shown.sprites, ['/reference-assets/aoe2/ui/map-panel.png']);
  assert.deepEqual(found.wbc2, { image: '/reference-assets/ui/hud-hero.png', screen: { width: 1024, height: 768 }, id: 'hud-hero' });
});
