import { lstat, readFile, realpath } from 'node:fs/promises';
import { join } from 'node:path';
import { counterCoverage, damageMatrix, effectiveAgainst, heroVsArmy, powerCurve } from './models/balance.js';

const slug = /^[a-z0-9-]+$/;

async function source(root, relative) {
  const file = join(root, relative);
  try {
    if (await realpath(file) !== file || !(await lstat(file)).isFile()) return null;
    return (await readFile(file, 'utf8')).replace(/^\uFEFF/, '');
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return null;
    throw error;
  }
}

function usableRules(rules) {
  return rules && ['flat', 'percentage', 'diminishing'].includes(rules.armorModel) &&
    (rules.armorModel !== 'diminishing' || rules.armorCurve?.halfReduction > 0) &&
    Number.isFinite(rules.minDamage) &&
    ['base', 'perSkill', 'min', 'max'].every(key => Number.isFinite(rules.hitChance?.[key]));
}

async function heroBand(root) {
  const decision = await source(root, 'design/decisions/hero-army-power.md');
  const front = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/.exec(decision)?.[1];
  if (!front || !/^status:[ \t]*decided[ \t]*\r?$/m.test(front)) return null;
  const match = /^heroShare:[ \t]*\[([\d.]+),[ \t]*([\d.]+)\][ \t]*\r?$/m.exec(front);
  if (!match) return null;
  const min = Number(match[1]);
  const max = Number(match[2]);
  const armySize = Number(/^armySize:[ \t]*(\d+)[ \t]*\r?$/m.exec(front)?.[1]);
  return min >= 0 && min <= max && max <= 1 && Number.isSafeInteger(armySize) && armySize > 0
    ? { min, max, armySize } : null;
}

export async function balanceRoute(response, query, { content, hubContent, json }) {
  const view = query.get('view');
  const race = query.get('race');
  const id = query.get('id');
  if (!['matrix', 'curve', 'coverage', 'unit', 'hero'].includes(view) ||
      (['coverage', 'unit'].includes(view) && !slug.test(race ?? '')) ||
      (['unit', 'hero'].includes(view) && !slug.test(id ?? ''))) {
    return json(response, 400, { error: 'Unknown balance view or record' });
  }
  const root = await realpath(content);
  const rules = JSON.parse(await source(root, 'systems/combat.json'));
  if (!usableRules(rules)) return json(response, 200, { unavailable: true });
  const { units, races, raceHeroes } = await hubContent();
  if (view === 'matrix') return json(response, 200, { units, values: damageMatrix(rules, units) });
  if (view === 'curve') return json(response, 200, { points: powerCurve(rules, units) });
  if (view === 'coverage') return json(response, 200, { coverage: counterCoverage(rules, units, race) });
  if (view === 'unit') {
    const attacker = units.find(unit => unit.race === race && unit.id === id);
    return json(response, 200, attacker ? effectiveAgainst(rules, units, attacker) : { unavailable: true });
  }
  const [record, progression, band] = await Promise.all([
    source(root, 'heroes/classes/' + id + '/class.json').then(JSON.parse),
    source(root, 'systems/progression.json').then(JSON.parse),
    heroBand(root),
  ]);
  if (!record || !progression) return json(response, 200, { unavailable: true });
  const allowed = record.races ?? races.filter(race => race.heroClasses?.includes(id)).map(race => race.id);
  const heroes = raceHeroes.filter(hero => allowed.includes(hero.race));
  return json(response, 200, { band, series: heroes.map(hero => ({
    name: hero.name,
    rows: heroVsArmy(rules, units, {
      ...hero, stats: { ...hero.stats, ...record.stats }, growth: record.growth, statCaps: record.statCaps,
    }, progression, band),
  })) });
}
