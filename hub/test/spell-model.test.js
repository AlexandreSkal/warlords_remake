import assert from 'node:assert/strict';
import { test } from 'node:test';

test('spell power starts at the base and grows per mastery level', async () => {
  const { spellPower } = await import('../server/models/spell-model.js');
  assert.equal(spellPower({ power: 24, scaling: 8 }, 1), 24);
  assert.equal(spellPower({ power: 24, scaling: 8 }, 3), 40);
  assert.equal(spellPower({ power: 24 }, 3), 24);
});
