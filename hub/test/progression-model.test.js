import assert from 'node:assert/strict';
import { test } from 'node:test';

test('XP begins at zero and accumulates the cost of reaching each level', async () => {
  const { xpThresholds } = await import('../server/models/progression-model.js');
  assert.deepEqual(xpThresholds({ levelCap: 4, xpCurve: { base: 100, growth: 50 } }), [0, 100, 250, 450]);
  assert.deepEqual(xpThresholds({ levelCap: 1, xpCurve: { base: 100, growth: 50 } }), [0]);
});
