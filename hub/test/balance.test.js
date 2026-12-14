import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const { rules, units } = JSON.parse(readFileSync(new URL('./fixtures/balance.json', import.meta.url), 'utf8'));

test('effective damage accounts for hit chance, armor, elapsed time and total cost', async () => {
  const { damageMatrix } = await import('../server/models/balance.js');
  const matrix = damageMatrix(rules, units);
  assert.equal(matrix[0][1], 0.8);
  assert.equal(matrix[1][0], 0.2);
});

test('coverage flags enemy tags without a counter and identifies a matching specialist', async () => {
  const { counterCoverage } = await import('../server/models/balance.js');
  const coverage = counterCoverage(rules, units, 'guard');
  assert.equal(coverage.find(row => row.threat === 'mounted').counter.name, 'Bow');
  assert.equal(coverage.find(row => row.threat === 'scout').status, 'No counter');
  assert.equal(coverage.find(row => row.threat === 'slash').status, 'No counter');
});

test('hero power is flagged against the decision band for the assigned tier', async () => {
  const { heroVsArmy } = await import('../server/models/balance.js');
  const progression = { levelCap: 2, xpCurve: { base: 100, growth: 0 }, tierLevels: { 1: 1 } };
  const hero = { ...units[0], growth: { hits: 40 } };
  const rows = heroVsArmy(rules, units, hero, progression, { min: 0.4, max: 0.6 });
  assert.deepEqual(rows.map(({ xp, status }) => [xp, status]), [[0, 'Within band'], [100, 'Outside band']]);
});

test('power curve groups points by race and tier and marks a dominated unit', async () => {
  const { powerCurve } = await import('../server/models/balance.js');
  const weak = { ...units[0], id: 'weak', cost: { gold: 8 }, stats: { ...units[0].stats, hits: 10 } };
  const points = powerCurve(rules, [...units, weak]);
  assert.deepEqual(points.map(({ unit, cost, power, status }) => [unit.id, cost, power, status]), [
    ['bow', 5, 80, 'On frontier'], ['rider', 10, 80, 'On frontier'], ['weak', 8, 40, 'Dominated'],
  ]);
});

test('effective matchups are ranked by expected DPS against other units', async () => {
  const { effectiveAgainst } = await import('../server/models/balance.js');
  const additional = { ...units[1], id: 'guarded', stats: { ...units[1].stats, armor: { pierce: 16 } } };
  const matchups = effectiveAgainst(rules, [...units, additional], units[0]);
  assert.equal(matchups.best[0].target.id, 'rider');
  assert.equal(matchups.worst[0].target.id, 'guarded');
});
