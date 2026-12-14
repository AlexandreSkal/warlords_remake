import { deepEqual } from 'node:assert/strict';
import { test } from 'node:test';
import { deriveTier, validateContent } from '../server/schema/index.js';
import { readFileSync } from 'node:fs';
import { mkdtemp, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { validateContentDirectory } from '../server/schema/read-content.js';

const fixture = JSON.parse(readFileSync(new URL('./fixtures/schema-v2.json', import.meta.url), 'utf8'));
const hallPath = 'buildings/shared/hall/building.json';
const knightPath = 'races/humans/units/knight/unit.json';

test('unit bonuses recognize tags declared by race heroes', () => {
  const files = structuredClone(fixture);
  files['races/humans/hero.json'] = { name: 'Hero', tags: ['champion'] };
  files[knightPath].bonuses[0].vsTag = 'champion';
  deepEqual(validateContent(files), { errors: [], warnings: [] });
});

for (const cost of [{ gold: 0, wood: 0 }, {}]) {
  test('only draft units accept cost ' + JSON.stringify(cost), () => {
    const files = structuredClone(fixture);
    files[knightPath].cost = cost;
    deepEqual(validateContent(files).errors, [{
      path: knightPath + '#cost', message: 'Expected at least one positive cost',
    }]);
    files[knightPath].draft = true;
    deepEqual(validateContent(files).errors, []);
  });
}

test('duplicate research across shared building levels is reported once for both races', () => {
  const files = structuredClone(fixture);
  files['races/elves/race.json'] = { ...files['races/humans/race.json'], name: 'Elves' };
  files[hallPath].levels.push({ ...files[hallPath].levels[0], level: 2 });
  deepEqual(validateContent(files).errors, [{
    path: hallPath + '#levels.1.research.0.id', message: 'Duplicate research id: steel',
  }]);
});

test('content validation warns and skips symbolic links', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-schema-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(join(root, 'invalid.txt'), 'invalid JSON');
  try {
    await symlink('invalid.txt', join(root, 'linked.json'), 'file');
  } catch (error) {
    if (process.platform !== 'win32' || !['EPERM', 'EACCES'].includes(error.code)) throw error;
    return t.skip('Windows does not grant file symlink creation');
  }
  deepEqual(await validateContentDirectory(root), {
    errors: [], warnings: [{ path: 'linked.json', message: 'Symbolic link skipped' }], validatedFiles: 0,
  });
});

test('a same-level research cycle is reported once at its explicit requirement', () => {
  const files = structuredClone(fixture);
  files[hallPath].levels.push({ level: 2, hits: 300, cost: { gold: 50 },
    research: [{ id: 'x' }], requires: ['research:x'] });
  deepEqual(validateContent(files).errors, [{
    path: hallPath + '#levels.1.requires.0', message: 'Building requirement cycle: hall@2 -> hall@2',
  }]);
});

test('a lower level requiring a higher level reports one cycle at the explicit requirement', () => {
  const files = structuredClone(fixture);
  files[hallPath].levels[0].requires = ['hall@2'];
  files[hallPath].levels.push({ level: 2, hits: 300, cost: { gold: 50 } });
  deepEqual(validateContent(files).errors, [{
    path: hallPath + '#levels.0.requires.0', message: 'Building requirement cycle: hall@1 -> hall@2 -> hall@1',
  }]);
});

test('local building levels and research take precedence over a shared building with the same ID', () => {
  const files = structuredClone(fixture);
  files['races/humans/buildings/hall/building.json'] = {
    name: 'Local Hall', draft: true, levels: [{ level: 2, research: [{ id: 'masonry' }] }],
  };
  Object.assign(files[knightPath], { producedBy: 'hall@2', requires: ['research:masonry'] });
  deepEqual(validateContent(files).errors, []);
  Object.assign(files[knightPath], { producedBy: 'hall@1', requires: ['research:steel'] });
  deepEqual(validateContent(files).errors.map(error => error.path), [
    knightPath + '#producedBy', knightPath + '#requires.0',
  ]);
});

test('a v2 race with a system-defined economy passes validation', () => {
  const report = validateContent({
    'systems/economy.json': { resources: ['gold'] },
    'races/humans/race.json': { name: 'Humans', resources: { primary: 'gold' } },
  });
  deepEqual(report, { errors: [], warnings: [] });
});

test('the conquest world reports asymmetric borders and repeated home races', () => {
  const files = {
    ...fixture,
    'world/maps/river/map.json': { name: 'River' },
    'world/world.json': {
      victory: { rule: 'control-all' },
      regions: [
        { id: 'east', name: 'East', homeRace: 'humans', adjacent: ['west'], benefit: { kind: 'gold', value: 5 }, map: 'river' },
        { id: 'west', name: 'West', homeRace: null, adjacent: ['east'], benefit: { kind: 'gold', value: 5 }, map: 'river' },
      ],
    },
  };
  deepEqual(validateContent(files).errors, []);
  const west = files['world/world.json'].regions[1];
  Object.assign(west, { homeRace: 'humans', adjacent: [], map: 'forest' });
  deepEqual(validateContent(files).errors.map(issue => issue.path).sort(), [
    'world/world.json#regions.0.adjacent.0',
    'world/world.json#regions.1.homeRace',
    'world/world.json#regions.1.map',
  ]);
});

test('derived tier uses resolved building levels and ignores unresolved gates and hero levels', () => {
  const buildings = new Map([['hall', { levels: [{ level: 2 }] }]]);
  deepEqual(deriveTier(['hall@2', 'missing@3', 'hall@8', 'hero@9', 'research:steel'], undefined, buildings), 2);
  deepEqual(deriveTier([]), 1);
});

test('maps, hero classes and spells report missing linked entities', () => {
  const files = {
    ...fixture,
    'world/maps/river/map.json': { name: 'River', races: ['humans', 'demons'], neutralUnits: ['wolf'] },
    'heroes/classes/warden/class.json': { name: 'Warden', profession: 'fighter', schools: ['earth'] },
    'magic/fire/spells/spark/spell.json': { name: 'Spark' },
  };
  deepEqual(validateContent(files).errors.map(issue => issue.path).sort(), [
    'heroes/classes/warden/class.json#profession',
    'heroes/classes/warden/class.json#schools.0',
    'magic/fire/spells/spark/spell.json',
    'world/maps/river/map.json#neutralUnits.0',
    'world/maps/river/map.json#races.1',
  ]);
});

test('research ids must be unique across a race’s shared and local buildings', () => {
  const files = {
    ...fixture,
    'races/humans/buildings/forge/building.json': {
      name: 'Forge', draft: true, levels: [{ level: 1, research: [{ id: 'steel' }] }],
    },
  };
  deepEqual(validateContent(files).errors.map(issue => issue.path), [
    'races/humans/buildings/forge/building.json#levels.0.research.0.id',
  ]);
});

test('the roster resolves shared production and research and reports invalid fields by path', () => {
  deepEqual(validateContent(fixture), { errors: [], warnings: [] });
  const files = structuredClone(fixture);
  const race = 'races/humans/race.json';
  const unit = 'races/humans/units/knight/unit.json';
  files[race].sharedBuildings.push('missing');
  files[unit].requires.push('research:missing', 'hero@0');
  files[unit].stats.armor.unknown = 1;
  files[unit].tier = 2;
  files[unit].cost.iron = 1;
  const { errors, warnings } = validateContent(files);
  deepEqual(errors.map(issue => issue.path).sort(), [
    race + '#sharedBuildings.1', unit + '#requires.2', unit + '#requires.3',
    unit + '#stats.armor.unknown', unit + '#tier',
  ].sort());
  deepEqual(warnings.map(issue => issue.path), [unit + '#cost']);
});

test('units report invalid progression inputs and warn on undeclared damage types', () => {
  const files = structuredClone(fixture);
  const path = 'races/humans/units/knight/unit.json';
  Object.assign(files[path], { producedBy: 'hall@2', veterancy: 'elite', popCost: -1, buildTime: -3 });
  Object.assign(files[path].stats, { combatSkill: 'high', damage: { min: 8, max: 2, type: 'fire' } });
  const { errors, warnings } = validateContent(files);
  deepEqual(errors.map(issue => issue.path).sort(), [
    '#buildTime', '#popCost', '#producedBy', '#stats.combatSkill',
    '#stats.damage.max', '#veterancy',
  ].map(field => path + field));
  deepEqual(warnings.map(issue => issue.path), [path + '#stats.damage.type']);
});

test('production and transitive shared building gates contribute to tier', () => {
  const buildings = new Map([
    ['hall', { levels: [{ level: 2 }] }],
    ['forge', { levels: [{ level: 1, requires: ['hall@2'] }] }],
  ]);
  deepEqual(deriveTier([], 'hall@2', buildings), 2);
  deepEqual(deriveTier([], 'forge@1', buildings), 2);
});

test('building requirement cycles report the closing requirement path', () => {
  const files = structuredClone(fixture);
  const hall = 'buildings/shared/hall/building.json';
  const forge = 'races/humans/buildings/forge/building.json';
  files[hall].levels[0].requires = ['forge@1'];
  files[forge] = { name: 'Forge', draft: true, levels: [{ level: 1, requires: ['hall@1'] }] };
  deepEqual(validateContent(files).errors, [{
    path: forge + '#levels.0.requires.0',
    message: 'Building requirement cycle: hall@1 -> forge@1 -> hall@1',
  }]);
});

test('published records require production, combat and economy fields while drafts may omit them', () => {
  const race = 'races/humans/race.json';
  const unit = 'races/humans/units/recruit/unit.json';
  const building = 'races/humans/buildings/forge/building.json';
  const files = {
    [race]: { name: 'Humans' },
    [unit]: { name: 'Recruit' },
    [building]: { name: 'Forge', levels: [{}] },
  };
  deepEqual(validateContent(files).errors.map(issue => issue.path).sort(), [
    race + '#resources',
    unit + '#buildTime', unit + '#cost', unit + '#producedBy',
    unit + '#stats.damage', unit + '#stats.hits',
    building + '#levels.0.cost', building + '#levels.0.hits', building + '#levels.0.level',
  ].sort());
  for (const data of Object.values(files)) data.draft = true;
  deepEqual(validateContent(files).errors, []);
  files[unit].stats = { hits: 0 };
  files[building].levels[0].hits = -1;
  deepEqual(validateContent(files).errors.map(issue => issue.path), [
    unit + '#stats.hits', building + '#levels.0.hits',
  ]);
});

test('roster and neutral units accept abilities outside the hero catalog', () => {
  const files = structuredClone(fixture);
  files['races/humans/units/knight/unit.json'].abilities = ['flying'];
  files['neutral/units/wolf/wolf.json'] = { name: 'Wolf', abilities: ['howl'] };
  files['races/humans/hero.json'] = { name: 'Hero', abilities: ['flying'] };
  deepEqual(validateContent(files).errors.map(issue => issue.path), [
    'races/humans/hero.json#abilities.0',
  ]);
});

test('world regions and maps reject reserved ids and repeated neighbors', () => {
  const files = {
    'world/maps/neutral/map.json': { name: 'Neutral' },
    'world/world.json': {
      victory: { rule: 'control-all' },
      regions: [
        { id: 'campaign', name: 'East', adjacent: ['west', 'west'], benefit: { kind: 'gold', value: 5 }, map: 'neutral' },
        { id: 'west', name: 'West', adjacent: ['campaign'], benefit: { kind: 'gold', value: 5 }, map: 'neutral' },
      ],
    },
  };
  deepEqual(validateContent(files).errors.map(issue => issue.path).sort(), [
    'world/maps/neutral/map.json',
    'world/world.json#regions.0.adjacent.1',
    'world/world.json#regions.0.id',
  ]);
});

test('unknown targets and uncollected costs warn, and shared errors list affected races once', () => {
  const files = structuredClone(fixture);
  const hall = 'buildings/shared/hall/building.json';
  const unit = 'races/humans/units/knight/unit.json';
  files['races/elves/race.json'] = {
    name: 'Elves', resources: { primary: 'gold', secondary: ['iron'] }, sharedBuildings: ['hall'],
  };
  files['races/dwarves/race.json'] = {
    name: 'Dwarves', resources: { primary: 'gold' }, sharedBuildings: ['hall'],
  };
  files['races/humans/buildings/forge/building.json'] = {
    name: 'Forge', draft: true, levels: [{ level: 1 }],
  };
  files[hall].levels[0].requires = ['forge@1'];
  files[unit].bonuses[0].vsTag = 'unknown';
  files[unit].cost.crystal = 4;
  files['systems/economy.json'].resources.push('crystal');
  deepEqual(validateContent(files), {
    errors: [{
      path: hall + '#levels.0.requires.0',
      message: 'Unresolved requirement: forge@1 (races: dwarves, elves)',
    }],
    warnings: [
      { path: hall + '#levels.0.research.0.cost.iron', message: 'Resource not collected by race dwarves: iron' },
      { path: unit + '#cost.crystal', message: 'Resource not collected by race humans: crystal' },
      { path: unit + '#bonuses.0.vsTag', message: 'No unit has tag: unknown' },
    ],
  });
});
