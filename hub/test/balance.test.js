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
  const hero = { ...units[0], stats: { ...units[0].stats, hits: 2000 }, growth: { hits: 6000 } };
  const rows = heroVsArmy(rules, units, hero, progression, { min: 0.4, max: 0.6, armySize: 10 });
  assert.equal(rows[0].equivalentUnits, 10);
  assert.equal(rows[0].share, 0.5);
  assert.deepEqual(rows.map(({ xp, status }) => [xp, status]), [[0, 'Within band'], [100, 'Outside band']]);
});

test('power curve groups points by race and tier and marks a dominated unit', async () => {
  const { powerCurve } = await import('../server/models/balance.js');
  const weak = { ...units[0], id: 'weak', cost: { gold: 8 }, stats: { ...units[0].stats, hits: 10 } };
  const points = powerCurve(rules, [...units, weak]);
  assert.deepEqual(points.map(({ unit, cost, power, status }) => [unit.id, cost, power, status]), [
    ['bow', 5, 60, 'On frontier'], ['rider', 10, 80, 'On frontier'], ['weak', 8, 30, 'Dominated'],
  ]);
});

test('effective matchups are ranked by expected DPS against other units', async () => {
  const { effectiveAgainst } = await import('../server/models/balance.js');
  const additional = { ...units[1], id: 'guarded', stats: { ...units[1].stats, armor: { pierce: 16 } } };
  const matchups = effectiveAgainst(rules, [...units, additional], units[0]);
  assert.deepEqual(matchups.best.map(row => row.target.id), ['rider']);
  assert.deepEqual(matchups.worst.map(row => row.target.id), ['guarded']);
});

test('a common target set gives identical units equal power and supports a single race', async () => {
  const { powerCurve } = await import('../server/models/balance.js');
  const bow = units[0];
  const otherBow = { ...bow, race: 'riders' };
  assert.deepEqual(powerCurve(rules, [bow, otherBow, units[1]]).slice(0, 2).map(point => point.power), [60, 60]);
  assert.equal(powerCurve(rules, [bow])[0]?.power, 50);
});

test('targets require positive hits and coverage distinguishes missing data from no counter', async () => {
  const { damageMatrix, counterCoverage } = await import('../server/models/balance.js');
  const incomplete = { ...units[0], stats: { ...units[0].stats, hits: 0, damage: undefined } };
  assert.equal(damageMatrix(rules, [incomplete, units[1]])[1][0], null);
  const coverage = counterCoverage(rules, [incomplete, units[1]], 'guard');
  assert.ok(coverage.length > 0);
  assert.ok(coverage.every(row => row.status === 'Insufficient combat data'));
});
