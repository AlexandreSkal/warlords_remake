import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { effectsRoute } from '../server/effects.js';
import { puffAt, sweep } from '../public/motion-dust.js';

// A ball that comes down, sweeps low from left to right in 0.2 s and goes up again. Metres, y up.
const path = Array.from({ length: 121 }, (_, step) => {
  const t = step / 120;
  const along = Math.min(Math.max((t - 0.4) / 0.2, 0), 1);
  return { t, x: 1.5 - 3 * along, y: 0.18 + 6 * (t - 0.5) ** 2, z: 1.3 };
});

test('dust rises only where the ball goes fast and low', () => {
  const { puffs, marks } = sweep(path);
  assert.ok(puffs.length > 40);
  assert.ok(puffs.every(puff => puff.at >= 0.4 && puff.at <= 0.62));
  assert.equal(marks.length, 1);
  assert.deepEqual(sweep(path.map(point => ({ ...point, y: point.y + 1, x: 0 }))), { puffs: [], marks: [] });
});

test('a ball that only swings high raises nothing', () => {
  assert.equal(sweep(path.map(point => ({ ...point, y: point.y + 1 }))).puffs.length, 0);
});

test('the burst comes where the ball is lowest, and earth is thrown on the way it goes', () => {
  const { puffs } = sweep(path);
  const burst = puffs.filter(puff => puff.burst);
  assert.ok(burst.length > 10);
  assert.ok(burst.every(puff => Math.abs(puff.at - 0.5) < 0.02));
  const earth = puffs.filter(puff => puff.earth);
  assert.ok(earth.reduce((sum, puff) => sum + puff.vx, 0) / earth.length < -1);
});

test('the same moment always looks the same, so it can be slowed down and scrubbed', () => {
  assert.deepEqual(sweep(path), sweep(path));
  const [puff] = sweep(path).puffs;
  assert.equal(puffAt(puff, puff.at - 0.01), null);
  assert.equal(puffAt(puff, puff.at + puff.life + 0.01), null);
  const seen = puffAt(puff, puff.at + puff.life / 2);
  assert.ok(seen.alpha > 0 && seen.alpha <= 0.5 && seen.size > 0);
});

test('dust stays low: the fight is seen over it', () => {
  for (const puff of sweep(path).puffs.filter(entry => !entry.earth)) {
    for (let age = 0; age < puff.life; age += 0.05) assert.ok(puffAt(puff, puff.at + age).y < 0.9);
  }
});

test('who raises dust is in the settings of the effects, which the Hub serves', async () => {
  const content = fileURLToPath(new URL('../../content', import.meta.url));
  const settings = JSON.parse(await readFile(content + '/effects/settings.json', 'utf8'));
  assert.ok(settings.sweeps.giant > 0);
  let sent;
  const json = (_, status, body) => { sent = { status, body }; };
  assert.equal(await effectsRoute({ method: 'GET' }, {}, '/api/effects/settings', null, { json, content }), true);
  assert.deepEqual(sent, { status: 200, body: settings });
});
