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
};
const problems = change => checkUnits(standard, { units: [{ ...light, ...change }] })[0].problems;

test('a unit inside the standard has no problems and points to its art', () => {
  assert.deepEqual(checkUnits(standard, { units: [light] }),
    [{ blueprint, name: 'BP_DwarfRunnerUnit', art: 'dwarves/dwarf-runner', problems: [] }]);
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

test('every unit in the game is inside the standard', async () => {
  const { units } = await loadUnitStandard(new URL('../../content', import.meta.url).pathname);
  assert.ok(units.length);
  assert.deepEqual(units.filter(unit => unit.problems.length), []);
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
  const after = await loadUnitStandard(content);
  assert.equal(after.audited, '2026-12-23T00:00:00Z');
  assert.equal(after.units.length, 1);
  assert.equal(after.steps.length, 10);
});
