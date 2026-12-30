import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { checkUnits, loadUnitStandard } from '../server/unit-standard.js';

const standard = JSON.parse(await readFile(new URL('../../content/art/unit-standard.json', import.meta.url), 'utf8'));
const blueprint = '/Game/Warlords/DwarfRunner/BP_DwarfRunnerUnit';
const light = {
  blueprint, name: 'BP_DwarfRunnerUnit', meshes: 1, materials: 1, bones: 30, topBone: 'root',
  triangles: 5000, vertices: 4000, farVertices: 300, versions: 3, movingClips: [], instanced: true, colorTexture: 2048, otherTexture: 1024,
  walkSpeed: 421, gaits: [{ clip: 'Walk', speed: 120 }, { clip: 'Run', speed: 380 }],
};
const speeds = { 'dwarves/dwarf-runner': 8 };
// Milliseconds a cell at Speed 0, 1, 2...: the table of WBC2 up to Speed 10.
const steps = [1200, 900, 800, 700, 600, 550, 525, 500, 475, 450, 430];
const check = (change, balance = speeds) => checkUnits(standard, { units: [{ ...light, ...change }] }, balance, steps)[0];
const problems = (change, balance) => check(change, balance).problems;

test('a unit inside the standard has no problems and points to its art', () => {
  const { movement, ...unit } = check({});
  assert.deepEqual(unit, { blueprint, name: 'BP_DwarfRunnerUnit', art: 'dwarves/dwarf-runner', problems: [] });
  assert.deepEqual(movement, {
    speed: 8, needs: 421, moves: 421, clip: 'Run', rate: 1.11, fits: true,
    gaits: [{ clip: 'Walk', speed: 120, from: 0, to: 0.3 }, { clip: 'Run', speed: 380, from: 3, to: 10 }],
  });
});

test('each skipped step is named with what was found', () => {
  for (const [change, step, text] of [
    [{ triangles: 25227 }, 'light', 'No low poly model: 25,227 triangles, the limit is 6,000.'],
    [{ meshes: 4 }, 'blender', 'Body and gear are not joined: 4 meshes, the limit is 1.'],
    [{ materials: 4 }, 'blender', 'Too many materials: 4, the limit is 1.'],
    [{ bones: 88 }, 'blender', 'Too many bones: 88, the limit is 35.'],
    [{ topBone: 'DwarfRig' }, 'blender', 'The top bone is DwarfRig, not root: walk clips jump forward and back.'],
    [{ movingClips: ['Walk'] }, 'blender', 'Clips that move the body by themselves: Walk.'],
    [{ versions: 1 }, 'unreal', 'No versions for far away: has 1, needs 3.'],
    [{ farVertices: 3134 }, 'unreal', 'The farthest version is too heavy: 3,134 vertices, the limit is 600.'],
    [{ colorTexture: 4096 }, 'blender', 'The colour texture is too large: 4,096 pixels, the limit is 2,048.'],
    [{ otherTexture: 2048 }, 'blender', 'The normal or ORM texture is too large: 2,048 pixels, the limit is 1,024.'],
    [{ otherTexture: undefined }, 'audit', 'The audit has no otherTexture for this unit.'],
    [{ instanced: false }, 'unreal', 'Not drawn together with its army on the GPU: run gpu_units.py.'],
    [{ instanced: undefined }, 'audit', 'The audit does not say if the unit is drawn on the GPU.'],
  ]) assert.deepEqual(problems(change), [{ step, text }]);
});

test('the clip nearest to the balance speed must fit it', () => {
  const run = speed => ({ gaits: [{ clip: 'Walk', speed: 77 }, { clip: 'Run', speed }] });
  assert.deepEqual(problems(run(237)), [{ step: 'animation',
    text: 'The animation does not fit the balance speed: speed 8 is 421 cm/s, the nearest clip (Run) covers 237 and plays 1.78 times as fast. From 0.75 to 1.5 fits. Make a clip near 421 cm/s.' }]);
  assert.match(problems(run(700))[0].text, /plays 0\.6 times as fast/);
  assert.deepEqual(problems(run(281)), []);
  assert.deepEqual(problems(run(561)), []);
  const slow = check({ walkSpeed: 333, gaits: [{ clip: 'Walk', speed: 77 }, { clip: 'Jog', speed: 240 }] }, { 'dwarves/dwarf-runner': 4 });
  assert.equal(slow.movement.clip, 'Jog');
  assert.deepEqual(slow.problems, []);
});

test('a jog of 208 cm/s does not fit an infantry that the match walks at 333 cm/s', () => {
  const jog = { walkSpeed: 333, gaits: [{ clip: 'Walk', speed: 80 }, { clip: 'Jog', speed: 208 }] };
  const { movement, problems } = check(jog, { 'dwarves/dwarf-runner': 4 });
  assert.deepEqual([movement.needs, movement.clip, movement.rate, movement.fits], [333, 'Jog', 1.6, false]);
  assert.equal(problems[0].step, 'animation');
});

test('a clip too slow or too fast for every Speed says so', () => {
  const { gaits } = check({ gaits: [{ clip: 'Walk', speed: 77 }, { clip: 'Run', speed: 380 }, { clip: 'Fly', speed: 900 }] }).movement;
  assert.deepEqual(gaits.map(({ from, to }) => [from, to]), [[null, null], [3, 10], [null, null]]);
});

test('between two whole Speeds the time is in proportion, past the table its end counts', () => {
  const needs = speed => check({}, { 'dwarves/dwarf-runner': speed }).movement.needs;
  assert.equal(needs(4.5), 348);
  assert.equal(needs(50), 465);
});

test('a new balance speed is reported until the unit follows it', () => {
  assert.deepEqual(problems({}, { 'dwarves/dwarf-runner': 9 }), [{ step: 'unreal',
    text: 'It moves at 421 cm/s in Unreal, the balance speed 9 asks for 444: import it again.' }]);
});

test('one way to move is not enough', () => {
  assert.deepEqual(problems({ gaits: [{ clip: 'Run', speed: 380 }] }),
    [{ step: 'animation', text: 'Too few ways to move: 1 (Run), needs 2.' }]);
});

test('without the numbers the movement is a problem, not a pass', () => {
  for (const change of [{ gaits: undefined }, { gaits: [] }, { gaits: [{ clip: 'Run', speed: 0 }] }, { walkSpeed: undefined }])
    assert.deepEqual(problems(change), [{ step: 'audit', text: 'The audit does not say how fast the unit and its clips move.' }]);
  assert.deepEqual(problems({}, {}), [{ step: 'animation', text: 'No balance speed for this unit, so its animation cannot be checked.' }]);
  assert.equal(check({ gaits: undefined }).movement, null);
});

test('every unit in the game is inside the standard', async () => {
  const { units } = await loadUnitStandard(new URL('../../content', import.meta.url).pathname);
  assert.ok(units.length);
  assert.deepEqual(units.filter(unit => unit.problems.length), []);
});

test('a hero may hold his weapon as a piece of its own', () => {
  const pieces = { meshes: 2, materials: 2 };
  assert.equal(problems(pieces).length, 2);
  const hero = (change, heroArt = ['dwarves/dwarf-runner']) => checkUnits({ ...standard, heroArt }, { units: [{ ...light, ...change }] }, speeds, steps)[0].problems;
  assert.deepEqual(hero(pieces), []);
  assert.equal(hero({ ...pieces, meshes: 3 }).length, 1);
  assert.equal(hero({ ...pieces, triangles: 6001 }).length, 1);
});

test('a body of a hero moves at the speed of the hero in the balance', async t => {
  const content = await mkdtemp(join(tmpdir(), 'warlords-bodies-'));
  t.after(() => rm(content, { recursive: true }));
  for (const folder of ['art/dwarves', 'balance/units', 'mechanics']) await mkdir(join(content, folder), { recursive: true });
  const write = (file, value) => writeFile(join(content, file), JSON.stringify(value));
  await write('art/unit-standard.json', { ...standard, art: { [blueprint]: 'dwarves/second-body' } });
  await write('art/dwarves/style.json', { heroBodies: [{ id: 'one', art: 'dwarf-hero' }, { id: 'two', art: 'second-body' }] });
  await write('balance/units/dwarf-hero.json', { id: 'dwarf-hero', stats: { speed: 8 } });
  await write('mechanics/move-speed.json', { tables: [{ id: 'step', rows: steps.map((ms, speed) => [speed, ms]) }] });
  await write('art/unreal-units.json', { units: [{ ...light, meshes: 2, materials: 2 }] });
  const [unit] = (await loadUnitStandard(content)).units;
  assert.deepEqual(unit.problems, []);
  assert.equal(unit.movement.needs, 421);
});

test('a far version is only judged when there are enough of them', () => {
  assert.equal(problems({ versions: 1, farVertices: 9000 }).length, 1);
});

test('a unit in the game without art in the Hub is reported', () => {
  assert.deepEqual(problems({ blueprint: '/Game/Warlords/New/BP_NewUnit' }),
    [{ step: 'concept', text: 'In the game without art in the Hub.' }]);
});

test('missing numbers count as a problem, not as a pass', () => {
  assert.deepEqual(problems({ triangles: undefined }), [{ step: 'audit', text: 'The audit has no triangles for this unit.' }]);
});

test('loads the files, and says when no audit was made', async t => {
  const content = await mkdtemp(join(tmpdir(), 'warlords-standard-'));
  t.after(() => rm(content, { recursive: true, force: true }));
  assert.equal(await loadUnitStandard(content), null);
  await mkdir(join(content, 'art'));
  await writeFile(join(content, 'art/unit-standard.json'), JSON.stringify(standard));
  const before = await loadUnitStandard(content);
  assert.equal(before.audited, null);
  assert.deepEqual(before.units, []);
  await writeFile(join(content, 'art/unreal-units.json'), JSON.stringify({ audited: '2026-12-23T00:00:00Z', units: [light] }));
  assert.match((await loadUnitStandard(content)).units[0].problems[0].text, /No balance speed/);
  await mkdir(join(content, 'balance/units'), { recursive: true });
  await mkdir(join(content, 'mechanics'));
  await writeFile(join(content, 'mechanics/move-speed.json'), JSON.stringify({ tables: [{ id: 'step', rows: steps.map((ms, speed) => [speed, ms]) }] }));
  await writeFile(join(content, 'balance/units/dwarf-runner.json'), JSON.stringify({ id: 'dwarf-runner', stats: { speed: 8 } }));
  const after = await loadUnitStandard(content);
  assert.equal(after.audited, '2026-12-23T00:00:00Z');
  assert.equal(after.units.length, 1);
  assert.deepEqual(after.units[0].problems, []);
  assert.equal(after.units[0].movement.speed, 8);
  assert.equal(after.movement.gaits, 2);
  assert.equal(after.steps.length, 10);
});

test('art named by its WBC2 id takes the speed of the unit that refers to it', async t => {
  const content = await mkdtemp(join(tmpdir(), 'warlords-standard-'));
  t.after(() => rm(content, { recursive: true, force: true }));
  for (const folder of ['art', 'mechanics', 'balance/units']) await mkdir(join(content, folder), { recursive: true });
  const eagle = '/Game/Warlords/Eagle/BP_EagleUnit';
  await writeFile(join(content, 'art/unit-standard.json'), JSON.stringify({ ...standard, art: { [eagle]: 'dwarves/aaeg' } }));
  await writeFile(join(content, 'art/unreal-units.json'), JSON.stringify({ units: [{ ...light, blueprint: eagle }] }));
  await writeFile(join(content, 'mechanics/move-speed.json'), JSON.stringify({ tables: [{ id: 'step', rows: steps.map((ms, speed) => [speed, ms]) }] }));
  await writeFile(join(content, 'balance/units/eagle.json'), JSON.stringify({ id: 'eagle', reference: 'AAEG', stats: { speed: 8 } }));
  const [unit] = (await loadUnitStandard(content)).units;
  assert.deepEqual(unit.problems, []);
  assert.equal(unit.movement.speed, 8);
});
