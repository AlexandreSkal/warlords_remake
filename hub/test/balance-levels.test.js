import assert from 'node:assert/strict';
import { test } from 'node:test';
import { xpForLevel } from '../server/models/progression-model.js';
import { spellPower } from '../server/models/spell-model.js';

test('analysis levels and mastery start at one', () => {
  assert.throws(() => xpForLevel({ base: 10, growth: 2 }, 0), RangeError);
  assert.throws(() => spellPower({ power: 10, scaling: 2 }, -1), RangeError);
});
