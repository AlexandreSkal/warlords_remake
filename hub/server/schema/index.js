import { validateLayout } from '../ui-layout.js';

const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const reservedWorldIds = new Set(['campaign', 'neutral', 'etheria', 'provinces']);
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const buildingLevel = /^([a-z0-9]+(?:-[a-z0-9]+)*)@([1-9][0-9]*)$/;
const list = value => Array.isArray(value) ? value : [];
const positiveInteger = value => Number.isSafeInteger(value) && value > 0;
const positive = value => Number.isFinite(value) && value > 0;
const nonnegative = value => Number.isFinite(value) && value >= 0;

function parseLevel(requirement) {
  const match = typeof requirement === 'string' && buildingLevel.exec(requirement);
  if (match && positiveInteger(Number(match[2]))) return { id: match[1], level: Number(match[2]) };
}

function visitBuildingGates(buildings, roots, onCycle = () => {}) {
  const research = new Map();
  for (const [id, building] of buildings) {
    for (const level of list(building.levels)) {
      if (!positiveInteger(level?.level)) continue;
      for (const entry of list(level.research)) {
        if (typeof entry?.id === 'string' && !research.has('research:' + entry.id)) {
          research.set('research:' + entry.id, id + '@' + level.level);
        }
      }
    }
  }
  const visited = new Set();
  const active = new Set();
  let tier = 1;
  function visit(value, source) {
    value = research.get(value) ?? value;
    const gate = parseLevel(value);
    if (!gate || gate.id === 'hero') return;
    if (active.has(value)) {
      const chain = [...active];
      onCycle(source, [...chain.slice(chain.indexOf(value)), value].join(' -> '));
      return;
    }
    if (visited.has(value)) return;
    const levels = list(buildings.get(gate.id)?.levels);
    const levelIndex = levels.findIndex(level => level?.level === gate.level);
    if (levelIndex < 0) return;
    tier = Math.max(tier, gate.level);
    active.add(value);
    list(levels[levelIndex]?.requires).forEach((requirement, index) =>
      visit(requirement, { id: gate.id, levelIndex, index }));
    const lower = levels.reduce((previous, level) =>
      positiveInteger(level?.level) && level.level < gate.level ? Math.max(previous, level.level) : previous, 0);
    if (lower) visit(gate.id + '@' + lower, source);
    active.delete(value);
    visited.add(value);
  }
  for (const root of roots) visit(root);
  return tier;
}

// Tier starts at 1 and takes the highest building level in production or
// requirements, including transitive prerequisites in the race catalog.
export function deriveTier(requires, producedBy, buildings = new Map()) {
  return visitBuildingGates(buildings, [producedBy, ...list(requires)]);
}

function declaredKeys(value) {
  if (Array.isArray(value)) return new Set(value.map(item => typeof item === 'string' ? item : item?.id).filter(key => typeof key === 'string'));
  return new Set(isObject(value) ? Object.keys(value) : []);
}

export function validateContent(files) {
  const errors = [];
  const warnings = [];
  const resources = declaredKeys(files['systems/economy.json']?.resources);
  const damageTypes = declaredKeys(files['systems/combat.json']?.damageTypes);
  const entries = Object.entries(files);
  const unitTags = new Set();
  for (const [path, data] of entries) {
    if (/^races\/[^/]+\/(?:hero|units\/[^/]+\/unit)\.json$|^neutral\/units\/[^/]+\/[^/]+\.json$/.test(path)) {
      for (const tag of list(data?.tags)) unitTags.add(tag);
    }
  }
  const shared = new Map();
  const races = new Map();
  const buildingPaths = new Map();
  const raceBuildings = new Map();
  for (const [path, data] of entries) {
    let match = /^races\/([^/]+)\/race\.json$/.exec(path);
    if (match && isObject(data)) races.set(match[1], data);
    match = /^buildings\/shared\/([^/]+)\/building\.json$/.exec(path);
    if (match && isObject(data)) shared.set(match[1], data);
    match = /^races\/([^/]+)\/buildings\/([^/]+)\/building\.json$/.exec(path);
    if (match && isObject(data)) {
      if (!raceBuildings.has(match[1])) raceBuildings.set(match[1], new Map());
      raceBuildings.get(match[1]).set(match[2], data);
    }
    if (match || /^buildings\/shared\/[^/]+\/building\.json$/.test(path)) buildingPaths.set(data, path);
  }

  const catalogs = new Map();
  for (const [id, race] of races) {
    const buildings = new Map();
    for (const key of list(race.sharedBuildings)) {
      if (shared.has(key)) buildings.set(key, shared.get(key));
    }
    for (const [key, building] of raceBuildings.get(id) ?? []) buildings.set(key, building);
    const research = new Set();
    for (const building of buildings.values()) {
      const local = new Set();
      list(building.levels).forEach((level, levelIndex) => {
        list(level?.research).forEach((entry, index) => {
          if (typeof entry?.id !== 'string' || !slug.test(entry.id)) return;
          if (local.has(entry.id)) return;
          local.add(entry.id);
          if (research.has(entry.id)) {
            errors.push({
              path: `${buildingPaths.get(building)}#levels.${levelIndex}.research.${index}.id`,
              message: `Duplicate research id for race ${id}: ${entry.id}`,
            });
          }
          research.add(entry.id);
        });
      });
    }
    catalogs.set(id, { id, buildings, research, race });
  }

  const cyclePaths = new Set();
  const checkCycles = buildings => {
    const roots = [];
    for (const [id, building] of buildings) {
      for (const level of list(building.levels)) {
        if (positiveInteger(level?.level)) roots.push(id + '@' + level.level);
      }
    }
    visitBuildingGates(buildings, roots, ({ id, levelIndex, index }, chain) => {
      const path = buildingPaths.get(buildings.get(id)) + '#levels.' + levelIndex + '.requires.' + index;
      if (cyclePaths.has(path)) return;
      cyclePaths.add(path);
      errors.push({ path, message: 'Building requirement cycle: ' + chain });
    });
  };
  const usedShared = new Set();
  for (const { buildings } of catalogs.values()) {
    checkCycles(buildings);
    for (const building of buildings.values()) usedShared.add(building);
  }
  checkCycles(new Map([...shared].filter(([, building]) => !usedShared.has(building))));

  for (const [path, data] of entries) {
    const fail = (field, message) => errors.push({ path: field ? `${path}#${field}` : path, message });
    if (path === 'ui/layout.json') {
      for (const { field, message } of validateLayout(data)) fail(field, message);
      continue;
    }
    const ui = /^ui\/([a-z0-9-]+)\.json$/.exec(path);
    if (ui) {
      if (!isObject(data)) { fail('', 'Expected a HUD record'); continue; }
      if (data.id !== ui[1]) fail('id', 'ID must match the file name');
      for (const key of ['name', 'purpose', 'notes', 'wbc2']) {
        if (key === 'wbc2' && data[key] === undefined) continue;
        if (typeof data[key] !== 'string' || !data[key].trim()) fail(key, 'Expected non-empty text');
      }
      if (typeof data.area !== 'string' || !/^(top|bottom|left|right|corner-(top|bottom)-(left|right))$/.test(data.area)) {
        fail('area', 'Expected an edge or corner');
      }
      if (data.draft !== undefined && typeof data.draft !== 'boolean') fail('draft', 'Expected a boolean');
      continue;
    }
    const warn = (field, message) => warnings.push({ path: path + '#' + field, message });
    const check = (value, field, valid, message) => {
      if (value !== undefined && !valid(value)) fail(field, message);
    };
    const ref = (value, field, target) => {
      if (typeof value !== 'string' || !slug.test(value) || !isObject(files[target(value)])) {
        fail(field, `Unknown reference: ${String(value)}`);
      }
    };
    const each = (value, field, visit) => {
      if (value === undefined) return;
      if (!Array.isArray(value)) return fail(field, 'Expected an array');
      value.forEach((item, index) => visit(item, `${field}.${index}`));
    };
    const numbers = (value, field, keys) => {
      if (value === undefined) return;
      if (!isObject(value)) return fail(field, 'Expected an object');
      for (const [key, amount] of Object.entries(value)) {
        if (!keys.has(key)) fail(`${field}.${key}`, `Unknown key: ${key}`);
        else if (!nonnegative(amount)) fail(`${field}.${key}`, 'Expected a nonnegative number');
      }
    };
    const cost = (value, field, owners) => {
      numbers(value, field, resources);
      if (!isObject(value)) return;
      if (owners.some(({ race }) => {
        const secondary = new Set(list(race?.resources?.secondary));
        return Object.keys(value).filter(key => secondary.has(key) && value[key] > 0).length > 1;
      })) {
        warn(field, 'Cost uses more than one secondary resource');
      }
      for (const [key, amount] of Object.entries(value)) {
        if (!resources.has(key) || !positive(amount)) continue;
        const missing = owners.filter(({ race }) =>
          isObject(race?.resources) && race.resources.primary !== key &&
          !list(race.resources.secondary).includes(key));
        if (missing.length) {
          const label = missing.length === 1 ? 'race ' : 'races ';
          warn(field + '.' + key, 'Resource not collected by ' + label +
            missing.map(owner => owner.id).sort().join(', ') + ': ' + key);
        }
      }
    };
    const resolvesRequirement = (value, catalog, production = false) => {
      const gate = parseLevel(value);
      if (!production && gate?.id === 'hero') return true;
      if (!production && typeof value === 'string' && value.startsWith('research:') &&
          catalog.research.has(value.slice('research:'.length))) return true;
      return gate && gate.id !== 'hero' &&
        list(catalog.buildings.get(gate.id)?.levels).some(level => level?.level === gate.level);
    };
    const requirement = (value, field, owners, production = false) => {
      const unresolved = owners.filter(owner => !resolvesRequirement(value, owner, production));
      if (!unresolved.length) return;
      const kind = production ? 'production building' : 'requirement';
      const raceIds = unresolved.map(owner => owner.id).filter(Boolean).sort();
      const context = isShared && raceIds.length ? ' (races: ' + raceIds.join(', ') + ')' : '';
      fail(field, 'Unresolved ' + kind + ': ' + String(value) + context);
    };
    if (path === 'world/world.json') {
      if (!isObject(data)) {
        fail('', 'Expected an object');
        continue;
      }
      if (!list(data.regions).length) fail('regions', 'Expected at least one region');
      if (data.victory?.rule !== 'control-all') fail('victory.rule', 'Expected control-all');
      const regions = new Map();
      const homes = new Set();
      list(data.regions).forEach((region, index) => {
        if (typeof region?.id !== 'string' || !slug.test(region.id) || regions.has(region.id)) {
          fail(`regions.${index}.id`, 'Expected a unique region id');
        } else {
          regions.set(region.id, region);
          if (reservedWorldIds.has(region.id)) fail('regions.' + index + '.id', 'Reserved world id');
        }
      });
      each(data.regions, 'regions', (region, field) => {
        if (!isObject(region)) return fail(field, 'Expected an object');
        if (typeof region.name !== 'string' || !region.name.trim()) fail(`${field}.name`, 'Expected a name');
        if (region.homeRace != null) {
          if (!races.has(region.homeRace)) fail(`${field}.homeRace`, 'Unknown home race');
          else if (homes.has(region.homeRace)) fail(`${field}.homeRace`, 'Race already has a home region');
          homes.add(region.homeRace);
        }
        if (region.adjacent === undefined) fail(`${field}.adjacent`, 'Expected an array');
        const adjacent = new Set();
        each(region.adjacent, `${field}.adjacent`, (id, at) => {
          if (adjacent.has(id)) return fail(at, 'Repeated adjacent region');
          adjacent.add(id);
          if (!regions.has(id) || id === region.id) fail(at, 'Expected another region id');
          else if (!list(regions.get(id).adjacent).includes(region.id)) fail(at, 'Adjacency must be symmetric');
        });
        if (typeof region.benefit?.kind !== 'string' || !region.benefit.kind.trim()) {
          fail(`${field}.benefit.kind`, 'Expected a benefit kind');
        }
        if (!Object.hasOwn(region.benefit ?? {}, 'value')) fail(`${field}.benefit.value`, 'Expected a benefit value');
        ref(region.map, `${field}.map`, id => `world/maps/${id}/map.json`);
      });
      continue;
    }
    const [, raceId, raceFile, unitId, buildingId] =
      /^races\/([^/]+)\/(?:(race|hero)\.json|units\/([^/]+)\/unit\.json|buildings\/([^/]+)\/building\.json)$/.exec(path) ?? [];
    const catalog = catalogs.get(raceId) ?? { buildings: new Map(), research: new Set() };
    const isShared = /^buildings\/shared\/[^/]+\/building\.json$/.test(path);
    const racePath = id => `races/${id}/race.json`;
    const schoolPath = id => `magic/${id}/school.json`;
    const abilityPath = id => `heroes/abilities/${id}.json`;
    const classPath = id => `heroes/classes/${id}/class.json`;
    const map = /^world\/maps\/([^/]+)\/map\.json$/.exec(path);
    const spell = /^magic\/([^/]+)\/spells\/[^/]+\/spell\.json$/.exec(path);
    const heroClass = /^heroes\/classes\/[^/]+\/class\.json$/.test(path);
    const neutral = /^neutral\/(units|objects)\/([^/]+)\/\2\.json$/.exec(path);
    const named = raceId || isShared || map || spell || heroClass || neutral ||
      /^magic\/[^/]+\/school\.json$|^heroes\/(?:(?:professions|abilities|skills)\/[^/]+\.json|items\/[^/]+\/item\.json)$/.test(path);
    const systemKeys = { 'systems/combat.json': 'damageTypes', 'systems/economy.json': 'resources' };
    if (/^systems\/(combat|economy|progression|magic)\.json$/.test(path)) {
      const field = systemKeys[path];
      if (!isObject(data)) fail('', 'Expected an object');
      else if (field && !declaredKeys(data[field]).size) fail(field, 'Expected system keys');
      continue;
    }
    if (!named) continue;
    if (!isObject(data)) {
      fail('', 'Expected an object');
      continue;
    }
    const required = (fields, prefix = '') => {
      if (data.draft === true) return;
      for (const [field, value] of Object.entries(fields)) {
        if (value === undefined) fail(prefix + field, 'Required field');
      }
    };
    if (typeof data.name !== 'string' || !data.name.trim()) fail('name', 'Expected a name');
    check(data.draft, 'draft', value => typeof value === 'boolean', 'Expected a boolean');
    if ((unitId || buildingId || isShared) && Object.hasOwn(data, 'tier')) {
      fail('tier', 'Tier is derived from requirements');
    }
    if (raceId && raceFile !== 'race' && !catalog.race) fail('', `Unknown race: ${raceId}`);

    if (map) {
      if (reservedWorldIds.has(map[1])) fail('', 'Reserved world id');
      each(data.races, 'races', (value, field) => ref(value, field, racePath));
      for (const [field, kind] of [['neutralUnits', 'units'], ['neutralObjects', 'objects']]) {
        each(data[field], field, (placement, at) => {
          const id = isObject(placement) ? placement.id : placement;
          ref(id, isObject(placement) ? `${at}.id` : at, key => `neutral/${kind}/${key}/${key}.json`);
        });
      }
    }
    if (spell) ref(spell[1], '', schoolPath);
    if (heroClass) {
      if (data.profession !== undefined) ref(data.profession, 'profession', id => `heroes/professions/${id}.json`);
      each(data.races, 'races', (value, field) => ref(value, field, racePath));
      each(data.schools, 'schools', (value, field) => ref(value, field, schoolPath));
      each(data.abilities, 'abilities', (value, field) => {
        if (isObject(value)) {
          ref(value.id, `${field}.id`, abilityPath);
          if (!positiveInteger(value.level)) fail(`${field}.level`, 'Expected a positive level');
        } else ref(value, field, abilityPath);
      });
    }
    if (neutral) {
      check(data.income, 'income', isObject, 'Expected an object');
      if (isObject(data.income)) {
        if (!resources.has(data.income.resource)) fail('income.resource', 'Unknown resource');
        if (!nonnegative(data.income.rate)) fail('income.rate', 'Expected a nonnegative number');
      }
    }
    if (raceFile === 'race') {
      required({ resources: data.resources });
      check(data.resources, 'resources', isObject, 'Expected an object');
      check(data.resources?.primary, 'resources.primary', value => resources.has(value), 'Unknown resource');
      each(data.resources?.secondary, 'resources.secondary', (value, field) =>
        check(value, field, key => resources.has(key), 'Unknown resource'));
      each(data.sharedBuildings, 'sharedBuildings', (value, field) => {
        if (!shared.has(value)) fail(field, `Unknown shared building: ${String(value)}`);
      });
      each(data.heroClasses, 'heroClasses', (value, field) => ref(value, field, classPath));
      each(data.schools, 'schools', (value, field) => ref(value, field, schoolPath));
    }
    if (raceFile === 'hero' || unitId || neutral?.[1] === 'units') {
      if (raceFile === 'hero') {
        each(data.abilities, 'abilities', (value, field) => ref(value, field, abilityPath));
      }
      check(data.stats, 'stats', isObject, 'Expected an object');
      const stats = data.stats;
      numbers(stats?.armor, 'stats.armor', damageTypes);
      check(stats?.hits, 'stats.hits', positive, 'Expected a positive number');
      for (const key of ['speed', 'view', 'range', 'combatSkill']) {
        check(stats?.[key], `stats.${key}`, nonnegative, 'Expected a nonnegative number');
      }
      const damage = stats?.damage;
      check(damage, 'stats.damage', isObject, 'Expected an object');
      if (isObject(damage)) {
        if (!damageTypes.has(damage.type)) fail('stats.damage.type', 'Unknown damage type');
        if (!nonnegative(damage.min)) fail('stats.damage.min', 'Expected a nonnegative number');
        if (!nonnegative(damage.max) || damage.max < damage.min) {
          fail('stats.damage.max', 'Expected a nonnegative number at least as large as minimum damage');
        }
      }
    }
    if (unitId) {
      const { cost: unitCost, buildTime, producedBy, stats } = data;
      required({ cost: unitCost, buildTime, producedBy });
      required({ hits: stats?.hits, damage: stats?.damage }, 'stats.');
      cost(data.cost, 'cost', [catalog]);
      if (data.draft !== true && isObject(unitCost) && !Object.values(unitCost).some(positive)) {
        fail('cost', 'Expected at least one positive cost');
      }
      if (data.producedBy !== undefined) requirement(data.producedBy, 'producedBy', [catalog], true);
      each(data.requires, 'requires', (value, field) => requirement(value, field, [catalog]));
      check(data.popCost, 'popCost', nonnegative, 'Expected a nonnegative number');
      check(data.buildTime, 'buildTime', nonnegative, 'Expected a nonnegative number');
      check(data.veterancy, 'veterancy', value => isObject(value) || Array.isArray(value), 'Expected an object or array');
      each(data.tags, 'tags', (value, field) => {
        if (typeof value !== 'string' || !slug.test(value)) fail(field, 'Expected a tag id');
      });
      each(data.bonuses, 'bonuses', (value, field) => {
        if (!isObject(value) || typeof value.vsTag !== 'string' || !slug.test(value.vsTag)) {
          fail(`${field}.vsTag`, 'Expected a tag id');
        } else if (!unitTags.has(value.vsTag)) {
          warn(field + '.vsTag', 'No unit has tag: ' + value.vsTag);
        }
        if (!nonnegative(value?.multiplier)) fail(`${field}.multiplier`, 'Expected a nonnegative multiplier');
      });
    }
    if (buildingId || isShared) {
      const levels = new Set();
      const researchIds = new Set();
      const users = isShared
        ? [...catalogs.values()].filter(entry => [...entry.buildings.values()].includes(data))
        : [catalog];
      if (isShared && !users.length) users.push({ buildings: shared, research: new Set() });
      if (!list(data.levels).length) fail('levels', 'Expected at least one building level');
      each(data.levels, 'levels', (level, field) => {
        if (!isObject(level)) return fail(field, 'Expected an object');
        required({ level: level.level, cost: level.cost, hits: level.hits }, field + '.');
        check(level.level, field + '.level', value => positiveInteger(value) && !levels.has(value), 'Expected a unique positive level');
        levels.add(level.level);
        if (Object.hasOwn(level, 'tier')) fail(`${field}.tier`, 'Tier is derived from requirements');
        check(level.hits, `${field}.hits`, positive, 'Expected a positive number');
        check(level.buildTime, `${field}.buildTime`, nonnegative, 'Expected a nonnegative number');
        numbers(level.armor, `${field}.armor`, damageTypes);
        cost(level.cost, `${field}.cost`, users);
        each(level.requires, `${field}.requires`, (value, at) => requirement(value, at, users));
        each(level.research, `${field}.research`, (research, at) => {
          if (!isObject(research)) return fail(at, 'Expected an object');
          if (typeof research.id !== 'string' || !slug.test(research.id)) fail(`${at}.id`, 'Expected a research id');
          else if (researchIds.has(research.id)) fail(`${at}.id`, 'Duplicate research id: ' + research.id);
          else researchIds.add(research.id);
          cost(research.cost, `${at}.cost`, users);
        });
      });
    }
  }
  return { errors, warnings };
}
