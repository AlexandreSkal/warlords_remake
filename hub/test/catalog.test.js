import test from 'node:test';
import assert from 'node:assert/strict';

test('Minotaurs share upgraded Eyrie training and report unresolved recruits', async () => {
  const { catalog } = await import('../server/catalog.js');
  const trees = [{race:'Minotaurs', buildings:[{code:'BAE0',tier:'2'}]}];
  const buildings = [0,1,2].map(level => ({name:'Eyrie', code:'BAE'+level, level,
    upgrade_chain:true, races:['Minotaurs'], produces:['Firebat','Harpy','Dragon','Unknown'].slice(0,level+2)}));
  const units = ['Firebat','Harpy','Dragon'].map((name,i) => ({name,code:'U'+i,races:['Daemons']}));
  const { races, warnings } = catalog(trees, buildings, units);
  assert.equal(races[0].buildings.length, 1);
  assert.equal(races[0].buildings[0].levels.length, 3);
  assert.deepEqual(races[0].units.map(unit => unit.trainedAt), [['bae0'],['bae0'],['bae0']]);
  assert.match(warnings[0].message, /Minotaurs.*Eyrie.*Unknown/);
});

test('units every race shares move to a Common race with their temples', async () => {
  const { catalog } = await import('../server/catalog.js');
  const all = ['Humans', 'Daemons'];
  const trees = all.map(race => ({ race, buildings: [] }));
  const buildings = [
    { name: 'Eyrie', code: 'BAE2', level: 0, races: ['Daemons'], produces: ['Dragon'] },
    { name: 'Celestial Temple', code: 'BTCE', level: 0, races: [], produces: ['Archon'] },
    { name: 'Infernal Temple', code: 'BTIN', level: 0, races: [], produces: ['Daemon', 'Quasit'] },
    { name: 'Gold Mine', code: 'BRG2', level: 2, races: [], cost_gold: 100 },
    { name: 'Gold Mine', code: 'BRG0', level: 0, races: [], cost_gold: 100 },
    { name: 'Quarry', code: 'BRS0', level: 0, races: [] },
    { name: 'Mausoleum', code: 'BZMA', level: 0, races: [], cost_gold: 100 },
    { name: 'Shrine', code: 'BMSH', level: 0, races: [] },
    { name: 'Spider Eggs', code: 'BMEG', level: 0, races: [] },
  ];
  const units = [
    { name: 'Archon', code: 'AAAR', races: all },
    { name: 'Daemon', code: 'AADE', races: all },
    { name: 'Dragon', code: 'AADR', races: all },
    { name: 'Quasit', code: 'AVBX', races: ['Daemons'] },
  ];
  const { races } = catalog(trees, buildings, units);
  const byId = Object.fromEntries(races.map(race => [race.id, race]));
  assert.deepEqual(races.map(race => race.id), ['humans', 'daemons', 'common']);
  assert.deepEqual(byId.humans.units.map(unit => unit.name), []);
  assert.deepEqual(byId.daemons.units.map(unit => unit.name), ['Quasit', 'Dragon']);
  const common = byId.common;
  assert.equal(common.name, 'Common');
  assert.deepEqual(common.buildings.map(b => [b.name, b.tier, b.trains]),
    [['Celestial Temple', 'C', ['aaar']], ['Infernal Temple', 'C', ['aade', 'avbx']], ['Gold Mine', 'M', []], ['Quarry', 'M', []],
      ['Shrine', 'Q', []], ['Mausoleum', 'Q', []]]);
  // The mines are found on the map, so they have no price (T231).
  const [gold, quarry, , mausoleum] = common.buildings.slice(2);
  assert.match(mausoleum.notes, /quests/); // T234
  assert.deepEqual(mausoleum.levels[0].cost, {});
  assert.deepEqual([gold.id, gold.levels.map(level => level.level), gold.levels[0].cost], ['brg0', [1, 3], {}]);
  assert.match(gold.notes, /^Gives gold\./);
  assert.match(quarry.notes, /^Gives stone\./);
  assert.deepEqual(common.units.map(unit => [unit.name, unit.trainedAt]).sort(),
    [['Archon', ['btce']], ['Daemon', ['btin']], ['Dragon', []], ['Quasit', ['btin']]]);
});

test('guardians are in Common and the spider eggs with the Dark Elves (T237)', async () => {
  const { catalog } = await import('../server/catalog.js');
  const trees = ['Dark Elves', 'Dark Dwarves'].map(race => ({ race, buildings: [] }));
  const buildings = [
    { name: 'Iron Golem', code: 'BWGI', level: 0, cost_metal: 250 },
    { name: 'Stone Golem', code: 'BWGS', level: 0, cost_stone: 200 },
    { name: 'Clay Golem', code: 'BWGC', level: 0, cost_stone: 100 },
    { name: 'Spider Eggs', code: 'BMEG', level: 0, cost_stone: 50 },
    { name: 'Wall of Ice', code: 'BWIC', level: 0, cost_crystal: 20 }, // T238
    { name: 'Circle of Power', code: 'BMCP', level: 0, cost_crystal: 100 }, // T240
    { name: 'Black Portal', code: 'BMBP', level: 0 },
    { name: 'Wall of Thorns', code: 'BWBR', level: 0 },
    { name: 'Shrine', code: 'BMSH', level: 0 },
    { name: 'Pyramid (Ruin)', code: 'BZPY', level: 0, cost_gold: 100 }, // T253
  ];
  const { races, warnings } = catalog(trees, buildings, [{ name: 'Stone Golem', code: 'AAIX', races: ['Dark Dwarves'] }]);
  const byId = Object.fromEntries(races.map(race => [race.id, race]));
  assert.deepEqual(warnings, []);
  // WBC2 calls them golems in its data and guardians in its manual; the golems are units.
  assert.deepEqual(byId.common.buildings.map(b => [b.id, b.name, b.tier]), [['bmsh', 'Shrine', 'Q'], ['bzpy', 'Pyramid', 'Q'],
    ['bwgc', 'Clay Guardian', 'G'], ['bwgs', 'Stone Guardian', 'G'], ['bwgi', 'Iron Guardian', 'G'], ['bwic', 'Wall of Ice', 'S'],
    ['bwbr', 'Wall of Thorns', 'S'], ['bmbp', 'Black Portal', 'S'], ['bmcp', 'Circle of Power', 'S']]);
  for (const summoned of byId.common.buildings.slice(-4)) {
    assert.match(summoned.notes, /[Ss]ummoned by .* magic.*not built/);
    assert.deepEqual(summoned.levels[0].cost, {});
  }
  assert.match(byId.common.buildings[1].notes, /no quest/);
  assert.match(byId.common.buildings[2].notes, /[Ss]ummoned.*not built/);
  for (const building of byId.common.buildings) assert.deepEqual(building.levels[0].cost, {});
  assert.deepEqual(byId['dark-elves'].buildings.map(b => [b.id, b.name, b.tier]), [['bmeg', 'Spider Eggs', 'E']]);
  assert.match(byId['dark-elves'].buildings[0].notes, /Queen Spider/);
  assert.deepEqual(byId['dark-elves'].buildings[0].levels[0].cost, {});
  assert.deepEqual(byId['dark-dwarves'].buildings, []);
  assert.deepEqual(byId['dark-dwarves'].units.map(unit => unit.name), ['Stone Golem']);
});

test('every level of a building keeps its own code, picture and hits (T243)', async () => {
  const { catalog } = await import('../server/catalog.js');
  const buildings = [0, 1].map(level => ({ name: 'Citadel ' + (level + 1), code: 'BKD' + level, level, upgrade_chain: true,
    races: ['Dwarves'], icon: 'icons/buildings/BKD' + level + '.png', hits: 500 + level * 100 }));
  const { races } = catalog([{ race: 'Dwarves', buildings: [] }], buildings, []);
  assert.deepEqual(races[0].buildings[0].levels.map(({ code, level, icon, hits }) => [code, level, icon, hits]),
    [['BKD0', 1, 'icons/buildings/BKD0.png', 500], ['BKD1', 2, 'icons/buildings/BKD1.png', 600]]);
});
