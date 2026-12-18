import assert from 'node:assert/strict';
import { readdir, readFile } from 'node:fs/promises';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { mechanicCatalog, validateEditable } from '../public/editable.js';

const content = fileURLToPath(new URL('../../content/', import.meta.url));

async function folder(name) {
  const files = (await readdir(content + name)).filter(file => file.endsWith('.json')).sort();
  return Promise.all(files.map(async file => [name + '/' + file, JSON.parse(await readFile(content + name + '/' + file, 'utf8'))]));
}

test('the seeded balance sheets, mechanics and attributes validate against the catalog', async () => {
  const [units, mechanics, attributes] = await Promise.all(['balance/units', 'mechanics', 'attributes'].map(folder));
  const catalog = mechanicCatalog(mechanics.map(([, document]) => document));
  for (const [path, document] of [...units, ...mechanics, ...attributes]) {
    assert.deepEqual(validateEditable(path, document, { catalog }), [], path);
  }
  assert.equal(units.length, 144);
  const knight = units.find(([path]) => path === 'balance/units/knight.json')[1];
  assert.equal(knight.stats.hits, 150);
  assert.equal(knight.stats.damage, 30);
});

test('every mechanic the owner listed is in the catalog, and Humans and Daemons units carry rules', async () => {
  const mechanics = new Map((await folder('mechanics')).map(([, document]) => [document.id, document]));
  for (const id of ['conversion', 'morale-aura', 'damage-multiplier', 'allowed-targets', 'weather-modifier',
    'race-bonus', 'melee-hit-table', 'missile-hit-table', 'armor', 'high-ground', 'slope-speed',
    'building-grid', 'hp-bar-visibility']) assert.ok(mechanics.has(id), id);
  assert.ok(!['combat', 'economy', 'progression'].some(id => mechanics.has(id)), 'system page ids stay free');
  const units = new Map((await folder('balance/units')).map(([, document]) => [document.id, document]));
  const mechanicsOf = id => (units.get(id).rules ?? []).map(rule => rule.mechanic);
  assert.deepEqual(mechanicsOf('pikeman'), ['damage-multiplier']);
  assert.deepEqual(units.get('pikeman').rules[0].params, { 'vs-tag': 'cavalry', multiplier: 3 });
  assert.deepEqual(mechanicsOf('knight-lord'), ['morale-aura']);
  assert.deepEqual(mechanicsOf('summoner'), ['conversion', 'spellcaster', 'devour-souls']);
});
