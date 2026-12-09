const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const buildingLevel = /^([a-z0-9]+(?:-[a-z0-9]+)*)@([1-9][0-9]*)$/;
const list = value => Array.isArray(value) ? value : [];
const positiveInteger = value => Number.isSafeInteger(value) && value > 0;
const nonnegative = value => Number.isFinite(value) && value >= 0;

function parseLevel(requirement) {
  const match = typeof requirement === 'string' && buildingLevel.exec(requirement);
  if (match && positiveInteger(Number(match[2]))) return { id: match[1], level: Number(match[2]) };
}

export function deriveTier(requires) {
  return list(requires).reduce((tier, requirement) => {
    const gate = parseLevel(requirement);
    return gate && gate.id !== 'hero' ? Math.max(tier, gate.level) : tier;
  }, 1);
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
      list(building.levels).forEach((level, levelIndex) => {
        list(level?.research).forEach((entry, index) => {
          if (typeof entry?.id !== 'string' || !slug.test(entry.id)) return;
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
    catalogs.set(id, { buildings, research, race });
  }

  for (const [path, data] of entries) {
    const fail = (field, message) => errors.push({ path: field ? `${path}#${field}` : path, message });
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
      if (isObject(value) && owners.some(({ race }) => {
        const secondary = new Set(list(race?.resources?.secondary));
        return Object.keys(value).filter(key => secondary.has(key) && value[key] > 0).length > 1;
      })) {
        warnings.push({ path: `${path}#${field}`, message: 'Cost uses more than one secondary resource' });
      }
    };
    const requirement = (value, field, catalog, production = false) => {
      const gate = parseLevel(value);
      if (!production && gate?.id === 'hero') return;
      if (!production && typeof value === 'string' && value.startsWith('research:') &&
          catalog.research.has(value.slice('research:'.length))) return;
      if (gate && gate.id !== 'hero' &&
          list(catalog.buildings.get(gate.id)?.levels).some(level => level?.level === gate.level)) return;
      fail(field, `Unresolved ${production ? 'production building' : 'requirement'}: ${String(value)}`);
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
        } else regions.set(region.id, region);
      });
      each(data.regions, 'regions', (region, field) => {
        if (!isObject(region)) return fail(field, 'Expected an object');
        if (typeof region.name !== 'string' || !region.name.trim()) fail(`${field}.name`, 'Expected a name');
        if (region.homeRace != null) {
          if (!races.has(region.homeRace)) fail(`${field}.homeRace`, 'Unknown home race');
          else if (homes.has(region.homeRace)) fail(`${field}.homeRace`, 'Race already has a home region');
          homes.add(region.homeRace);
        }
        if (!Array.isArray(region.adjacent)) fail(`${field}.adjacent`, 'Expected an array');
        else each(region.adjacent, `${field}.adjacent`, (id, at) => {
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
    if (/^world\/(campaign|neutral)\//.test(path)) {
      fail('', 'Reserved world id');
      continue;
    }
    const racePath = id => `races/${id}/race.json`;
    const schoolPath = id => `magic/${id}/school.json`;
    const abilityPath = id => `heroes/abilities/${id}.json`;
    const classPath = id => `heroes/classes/${id}/class.json`;
    const map = /^world\/(?:[^/]+\/)?maps\/[^/]+\/map\.json$/.test(path);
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
    if (typeof data.name !== 'string' || !data.name.trim()) fail('name', 'Expected a name');
    check(data.draft, 'draft', value => typeof value === 'boolean', 'Expected a boolean');
    if ((unitId || buildingId || isShared) && Object.hasOwn(data, 'tier')) {
      fail('tier', 'Tier is derived from requirements');
    }
    if (raceId && raceFile !== 'race' && !catalog.race) fail('', `Unknown race: ${raceId}`);

    if (map) {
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
      each(data.abilities, 'abilities', (value, field) => ref(value, field, abilityPath));
      check(data.stats, 'stats', isObject, 'Expected an object');
      const stats = data.stats;
      numbers(stats?.armor, 'stats.armor', damageTypes);
      for (const key of ['hits', 'speed', 'view', 'range', 'combatSkill']) {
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
      cost(data.cost, 'cost', [catalog]);
      if (data.producedBy !== undefined) requirement(data.producedBy, 'producedBy', catalog, true);
      each(data.requires, 'requires', (value, field) => requirement(value, field, catalog));
      check(data.popCost, 'popCost', nonnegative, 'Expected a nonnegative number');
      check(data.buildTime, 'buildTime', nonnegative, 'Expected a nonnegative number');
      check(data.veterancy, 'veterancy', value => isObject(value) || Array.isArray(value), 'Expected an object or array');
      each(data.tags, 'tags', (value, field) => {
        if (typeof value !== 'string' || !slug.test(value)) fail(field, 'Expected a tag id');
      });
      each(data.bonuses, 'bonuses', (value, field) => {
        if (!isObject(value) || typeof value.vsTag !== 'string' || !slug.test(value.vsTag)) {
          fail(`${field}.vsTag`, 'Expected a tag id');
        }
        if (!nonnegative(value?.multiplier)) fail(`${field}.multiplier`, 'Expected a nonnegative multiplier');
      });
    }
    if (buildingId || isShared) {
      const levels = new Set();
      const users = isShared
        ? [...catalogs.values()].filter(entry => [...entry.buildings.values()].includes(data))
        : [catalog];
      if (isShared && !users.length) users.push({ buildings: shared, research: new Set() });
      if (!list(data.levels).length) fail('levels', 'Expected at least one building level');
      each(data.levels, 'levels', (level, field) => {
        if (!isObject(level)) return fail(field, 'Expected an object');
        if (!positiveInteger(level.level) || levels.has(level.level)) fail(`${field}.level`, 'Expected a unique positive level');
        levels.add(level.level);
        if (Object.hasOwn(level, 'tier')) fail(`${field}.tier`, 'Tier is derived from requirements');
        check(level.hits, `${field}.hits`, nonnegative, 'Expected a nonnegative number');
        check(level.buildTime, `${field}.buildTime`, nonnegative, 'Expected a nonnegative number');
        numbers(level.armor, `${field}.armor`, damageTypes);
        cost(level.cost, `${field}.cost`, users);
        each(level.requires, `${field}.requires`, (value, at) => {
          for (const user of users) requirement(value, at, user);
        });
        each(level.research, `${field}.research`, (research, at) => {
          if (!isObject(research)) return fail(at, 'Expected an object');
          if (typeof research.id !== 'string' || !slug.test(research.id)) fail(`${at}.id`, 'Expected a research id');
          cost(research.cost, `${at}.cost`, users);
        });
      });
    }
  }
  return { errors, warnings };
}
