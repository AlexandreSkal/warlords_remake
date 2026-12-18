import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadUiReference } from '../server/wbc2-ui.js';

const notes = fileURLToPath(new URL('../../reverse-engineering/notes/wbc2-ui.json', import.meta.url));

async function withReference(files, run) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-ui-'));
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

test('the UI reference lists the WBC2 screens with labelled regions inside each image', async () => {
  const result = await withReference({}, reference => loadUiReference(notes, reference));
  const ids = result.screens.map(screen => screen.id);
  for (const id of ['main-menu', 'hud-hero', 'hud-group', 'hud-building', 'production-dialog', 'spellbook',
    'minimap', 'message-bar']) assert.ok(ids.includes(id), id);
  assert.deepEqual(result.screen, { width: 1024, height: 768 });
  const hero = result.screens.find(screen => screen.id === 'hud-hero');
  assert.deepEqual(hero.regions.find(region => region.id === 'minimap').box, [132, 624, 128, 128]);
  for (const screen of result.screens) {
    const [left, top, width, height] = screen.frame;
    assert.equal(new Set(screen.regions.map(region => region.id)).size, screen.regions.length, screen.id);
    for (const { id, label, box: [x, y, w, h] } of screen.regions) {
      assert.ok(label, screen.id + ' ' + id);
      assert.ok(w > 0 && h > 0 && x >= left && y >= top && x + w <= left + width && y + h <= top + height,
        `${screen.id}/${id} lies inside its image`);
    }
  }
});

test('images and hot keys come from the extracted folder and are null when missing', async () => {
  const empty = await withReference({}, reference => loadUiReference(notes, reference));
  assert.equal(empty.missing, true);
  assert.equal(empty.hotkeys, null);
  assert.ok(empty.screens.every(screen => screen.image === null && screen.fallback === null));

  const hotkeys = [{ section: 'Hero', rows: [{ action: 'Open hero\'s spellbook', key: 'S' }] }];
  const found = await withReference({
    'ui/hud-hero.png': 'png', 'ui/sprites/SpellPopup.png': 'png', 'ui/hotkeys.json': JSON.stringify(hotkeys),
  }, reference => loadUiReference(notes, reference));
  assert.equal(found.missing, false);
  assert.deepEqual(found.hotkeys, hotkeys);
  const byId = Object.fromEntries(found.screens.map(screen => [screen.id, screen]));
  assert.equal(byId['hud-hero'].image, '/reference-assets/ui/hud-hero.png');
  assert.equal(byId['hud-group'].image, null);
  assert.equal(byId.spellbook.image, null);
  assert.equal(byId.spellbook.fallback, '/reference-assets/ui/sprites/SpellPopup.png');
  assert.deepEqual(byId.spellbook.sprites, []);
});
