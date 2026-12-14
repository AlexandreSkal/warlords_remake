import { combatOutcome } from './combat-model.js';
import { xpForLevel } from './progression-model.js';

function totalCost(unit) {
  return Object.values(unit.cost ?? {}).reduce((total, cost) => total + cost, 0);
}

function dps(rules, attacker, defender) {
  const interval = attacker.attackInterval ?? 1;
  const hits = defender.stats?.hits;
  if (!attacker.stats?.damage || !Number.isFinite(hits) || hits <= 0 ||
      !Number.isFinite(interval) || interval <= 0) return null;
  const damage = combatOutcome(rules, attacker, defender).expectedDamage;
  return Number.isFinite(damage) ? damage / interval : null;
}

// Intervals are seconds. Records without an interval use one attack per second.
// Resource amounts contribute equally to total cost.
export function damageMatrix(rules, units) {
  return units.map(attacker => units.map(defender => {
    const damage = dps(rules, attacker, defender);
    const cost = totalCost(attacker);
    return damage === null || !Number.isFinite(cost) || cost <= 0 ? null : damage / cost;
  }));
}

function average(values) {
  return values.length ? values.reduce((total, value) => total + value, 0) / values.length : null;
}

export function counterCoverage(rules, units, race) {
  const roster = units.filter(unit => unit.race === race);
  const enemies = units.filter(unit => unit.race !== race && unit.stats?.damage);
  const threats = {
    'Damage type': enemy => [enemy.stats.damage.type],
    Tag: enemy => enemy.tags ?? [],
  };
  return Object.entries(threats).flatMap(([kind, keys]) =>
    [...new Set(enemies.flatMap(keys))].sort().map(threat => {
      const targets = enemies.filter(enemy => keys(enemy).includes(threat));
      const candidates = roster.map(counter => {
        const gains = targets.flatMap(enemy => {
          const attacker = kind === 'Tag' ? counter : enemy;
          const defender = kind === 'Tag' ? enemy : counter;
          const baseline = kind === 'Tag'
            ? { ...enemy, tags: enemy.tags.filter(tag => tag !== threat) }
            : { ...counter, stats: { ...counter.stats, armor: {} } };
          const actual = dps(rules, attacker, defender);
          const comparison = dps(rules, attacker, baseline);
          if (actual === null || comparison === null) return [];
          return [kind === 'Tag' ? actual - comparison : comparison - actual];
        });
        return { counter, gain: average(gains) };
      });
      const best = candidates.filter(row => row.gain > 0).sort((a, b) => b.gain - a.gain)[0];
      const computable = candidates.some(row => row.gain !== null);
      const status = best ? 'Covered' : computable ? 'No counter' : 'Insufficient combat data';
      return { kind, threat, counter: best?.counter ?? null, status };
    }));
}

function combatPower(rules, unit, targets) {
  const hits = unit.stats?.hits;
  if (!Number.isFinite(hits) || hits <= 0) return null;
  const damage = average(targets.map(target => dps(rules, unit, target)).filter(value => value !== null));
  return damage === null ? null : damage * hits;
}

export function powerCurve(rules, units) {
  const points = units.map(unit => ({
    unit, cost: totalCost(unit),
    power: combatPower(rules, unit, units),
  })).filter(point => Number.isFinite(point.cost) && point.cost > 0 && point.power !== null);
  return points.map(point => {
    const dominated = points.some(other => other.unit.race === point.unit.race &&
      other.unit.derivedTier === point.unit.derivedTier &&
      other.cost <= point.cost && other.power >= point.power &&
      (other.cost < point.cost || other.power > point.power));
    return { ...point, status: dominated ? 'Dominated' : 'On frontier' };
  });
}

export function effectiveAgainst(rules, units, attacker) {
  const matchups = units.filter(target => target.race !== attacker.race)
    .map(target => ({ target, damage: dps(rules, attacker, target) }))
    .filter(row => row.damage !== null);
  matchups.sort((a, b) => b.damage - a.damage);
  return { best: matchups.slice(0, 3), worst: matchups.slice(-3).reverse() };
}

export function heroVsArmy(rules, units, hero, progression, band) {
  const { levelCap, xpCurve, tierLevels = {} } = progression;
  if (!Number.isSafeInteger(levelCap) || levelCap < 1 || !Number.isFinite(xpCurve?.base) ||
      !Number.isFinite(xpCurve?.growth)) return [];
  const tiers = Object.entries(tierLevels).map(([tier, level]) => [Number(tier), level])
    .filter(([tier, level]) => Number.isInteger(tier) && tier >= 1 && Number.isInteger(level) && level >= 1)
    .sort((a, b) => b[0] - a[0]);
  const targets = units.filter(unit => unit.race !== hero.race);
  const armies = new Map();
  return Array.from({ length: levelCap }, (_, index) => {
    const level = index + 1;
    const tier = tiers.find(([, gate]) => level >= gate)?.[0] ?? null;
    if (!armies.has(tier)) {
      const powers = units.filter(unit => unit.race === hero.race && unit.derivedTier === tier)
        .map(unit => combatPower(rules, unit, targets));
      armies.set(tier, powers.length && powers.every(power => power !== null)
        ? average(powers) : null);
    }
    const averageUnitPower = armies.get(tier);
    const stats = { ...hero.stats };
    for (const key of ['hits', 'combatSkill']) {
      if (Number.isFinite(stats[key])) {
        stats[key] = Math.min(hero.statCaps?.[key] ?? Infinity, stats[key] + index * (hero.growth?.[key] ?? 0));
      }
    }
    const power = combatPower(rules, { ...hero, stats }, targets);
    // Simultaneous attackers scale combined DPS and total hits by their count.
    const equivalentUnits = power !== null && averageUnitPower > 0
      ? Math.sqrt(power / averageUnitPower) : null;
    const armySize = band?.armySize ?? null;
    const share = equivalentUnits !== null && armySize > 0
      ? equivalentUnits / (equivalentUnits + armySize) : null;
    let status = 'Insufficient combat or tier data';
    if (share !== null) status = share >= band.min && share <= band.max ? 'Within band' : 'Outside band';
    return { level, xp: xpForLevel(xpCurve, level), tier, power, averageUnitPower, equivalentUnits, armySize, share, status };
  });
}
