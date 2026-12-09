import assert from 'node:assert/strict';
import { test } from 'node:test';
import { deriveTier } from '../server/schema/index.js';

test('research and lower building prerequisites contribute to derived tier', () => {
  const buildings = new Map([
    ['hall', { levels: [{ level: 1, requires: ['forge@4'] }, { level: 2 }] }],
    ['forge', { levels: [{ level: 4, research: [{ id: 'steel' }] }] }],
  ]);
  assert.equal(deriveTier(['research:steel', 'hero@12'], undefined, buildings), 4);
  assert.equal(deriveTier([], 'hall@2', buildings), 4);
});
