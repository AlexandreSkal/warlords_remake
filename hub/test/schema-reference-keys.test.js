import { deepEqual, equal } from 'node:assert/strict';
import { test } from 'node:test';
import { referenceKey } from '../server/reference-keys.js';

test('reference keys identify records independently of row order', () => {
  const records = [
    ['units', { code: 'URES' }, 'URES'],
    ['buildings', { code: 'BKP0' }, 'BKP0'],
    ['spells', { school: 'High Magic', id: 12 }, 'high-magic/12'],
    ['hero-classes', { name: 'High Wizard' }, 'high-wizard'],
    ['hero-races', { race: 'Dark Elf' }, 'dark-elf'],
    ['hero-abilities', { owner: 'Dark Elf', name: 'Night Vision' }, 'dark-elf/night-vision'],
    ['hero-skills', { skill: 'Sword Mastery' }, 'sword-mastery'],
    ['items', { id: 0 }, 'item-0'],
  ];
  for (const rows of [records, [...records].reverse()]) {
    deepEqual(rows.map(([dataset, row]) => referenceKey(dataset, row)), rows.map(row => row[2]));
  }
});

test('numeric-only keys and records missing stable identity are rejected', () => {
  equal(referenceKey('units', { code: '1234' }), null);
  equal(referenceKey('buildings', { code: 'hall/2' }), null);
  equal(referenceKey('hero-classes', { name: '123' }), null);
  equal(referenceKey('spells', { school: 'Fire', id: null }), null);
  equal(referenceKey('unknown', { code: 'URES' }), null);
});
