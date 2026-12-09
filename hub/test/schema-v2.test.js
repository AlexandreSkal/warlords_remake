import { deepEqual } from 'node:assert/strict';
import { test } from 'node:test';
import { deriveTier, validateContent } from '../server/schema/index.js';
import { readFileSync } from 'node:fs';

const fixture = JSON.parse(readFileSync(new URL('./fixtures/schema-v2.json', import.meta.url), 'utf8'));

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

test('derived tier uses building gates and ignores research and hero levels', () => {
  deepEqual(deriveTier(['hall@2', 'forge@3', 'hero@9', 'research:steel']), 3);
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
      name: 'Forge', levels: [{ level: 1, research: [{ id: 'steel' }] }],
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
  files['world/campaign/world.json'] = { name: 'Campaign' };
  const { errors, warnings } = validateContent(files);
  deepEqual(errors.map(issue => issue.path).sort(), [
    race + '#sharedBuildings.1', unit + '#requires.2', unit + '#requires.3',
    unit + '#stats.armor.unknown', unit + '#tier', 'world/campaign/world.json',
  ].sort());
  deepEqual(warnings.map(issue => issue.path), [unit + '#cost']);
});

test('units report invalid production, damage types and progression inputs', () => {
  const files = structuredClone(fixture);
  const path = 'races/humans/units/knight/unit.json';
  Object.assign(files[path], { producedBy: 'hall@2', veterancy: 'elite', popCost: -1, buildTime: -3 });
  Object.assign(files[path].stats, { combatSkill: 'high', damage: { min: 8, max: 2, type: 'fire' } });
  deepEqual(validateContent(files).errors.map(issue => issue.path).sort(), [
    '#buildTime', '#popCost', '#producedBy', '#stats.combatSkill',
    '#stats.damage.max', '#stats.damage.type', '#veterancy',
  ].map(field => path + field));
});
