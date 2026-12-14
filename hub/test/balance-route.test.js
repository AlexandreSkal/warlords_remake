import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

test('balance API returns design matchups and handles missing design rules', async () => {
  const { balanceRoute } = await import('../server/balance-route.js');
  const content = fileURLToPath(new URL('../e2e/fixtures/content/', import.meta.url));
  const units = [{
    name: 'Scout', race: 'rangers', cost: { gold: 10 },
    stats: { hits: 10, damage: { min: 10, max: 10, type: 'piercing' } },
  }];
  const run = content => balanceRoute(null, new URLSearchParams('view=matrix'), {
    content, hubContent: async () => ({ units }), json: (_, status, body) => ({ status, body }),
  });
  const result = await run(content);
  assert.equal(result.status, 200);
  assert.equal(result.body.values[0][0], 0.7);
  assert.deepEqual((await run(fileURLToPath(new URL('./fixtures/', import.meta.url)))).body, { unavailable: true });
});

test('hero API reads a decided band from design records', async () => {
  const { balanceRoute } = await import('../server/balance-route.js');
  const { units } = JSON.parse(readFileSync(new URL('./fixtures/balance.json', import.meta.url), 'utf8'));
  const result = await balanceRoute(null, new URLSearchParams('view=hero&id=warden'), {
    content: fileURLToPath(new URL('./fixtures/balance-content/', import.meta.url)),
    hubContent: async () => ({ units, races: [], raceHeroes: [{ ...units[0], stats: { ...units[0].stats, hits: 2000 } }] }),
    json: (_, status, body) => ({ status, body }),
  });
  assert.equal(result.status, 200);
  assert.deepEqual(result.body.band, { min: 0.4, max: 0.6, armySize: 10 });
  assert.deepEqual(result.body.series[0].rows.map(({ status }) => status), ['Within band', 'Outside band']);
});
