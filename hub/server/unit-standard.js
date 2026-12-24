// The standard every unit in the game must follow, and what the units in the
// Unreal project miss (T153). content/art/unit-standard.json is the rule,
// content/art/unreal-units.json what ue_unit_audit.py found in Unreal.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';

const count = value => value.toLocaleString('en-US');

export function checkUnits({ limits, art }, { units }) {
  return units.map(unit => {
    const problems = [];
    const report = (step, text) => problems.push({ step, text });
    const known = key => {
      if (Number.isFinite(unit[key])) return true;
      report('audit', 'The audit has no ' + key + ' for this unit.');
      return false;
    };
    const over = (key, step, text) => {
      if (known(key) && unit[key] > limits[key]) report(step, text(count(unit[key]), count(limits[key])));
    };
    if (!art[unit.blueprint]) report('concept', 'In the game without art in the Hub.');
    over('triangles', 'light', (has, limit) => `No low poly model: ${has} triangles, the limit is ${limit}.`);
    over('meshes', 'blender', (has, limit) => `Body and gear are not joined: ${has} meshes, the limit is ${limit}.`);
    over('materials', 'blender', (has, limit) => `Too many materials: ${has}, the limit is ${limit}.`);
    over('colorTexture', 'blender', (has, limit) => `The colour texture is too large: ${has} pixels, the limit is ${limit}.`);
    over('otherTexture', 'blender', (has, limit) => `The normal or ORM texture is too large: ${has} pixels, the limit is ${limit}.`);
    over('bones', 'blender', (has, limit) => `Too many bones: ${has}, the limit is ${limit}.`);
    if (unit.topBone !== 'root') report('blender', `The top bone is ${unit.topBone}, not root: walk clips jump forward and back.`);
    if (unit.movingClips?.length) report('blender', 'Clips that move the body by themselves: ' + unit.movingClips.join(', ') + '.');
    if (known('versions')) {
      if (unit.versions < limits.versions) report('unreal', `No versions for far away: has ${unit.versions}, needs ${limits.versions}.`);
      else over('farVertices', 'unreal', (has, limit) => `The farthest version is too heavy: ${has} vertices, the limit is ${limit}.`);
    }
    if (unit.instanced === false) report('unreal', 'Not drawn together with its army on the GPU: run gpu_units.py.');
    else if (unit.instanced !== true) report('audit', 'The audit does not say if the unit is drawn on the GPU.');
    return { blueprint: unit.blueprint, name: unit.name, art: art[unit.blueprint] ?? null, problems };
  });
}

async function readJson(file) {
  try {
    return JSON.parse(await readFile(file, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

// Null when the content has no standard.
export async function loadUnitStandard(content) {
  const standard = await readJson(join(content, 'art/unit-standard.json'));
  if (!standard) return null;
  const audit = await readJson(join(content, 'art/unreal-units.json'));
  const { summary, steps, limits, limitsNote, heroes } = standard;
  return { summary, steps, limits, limitsNote, heroes, audited: audit?.audited ?? null, units: audit ? checkUnits(standard, audit) : [] };
}

// The steps and limits of buildings (T173), or null. They are not audited in Unreal yet.
export async function loadBuildingStandard(content) {
  const standard = await readJson(join(content, 'art/building-standard.json'));
  if (!standard) return null;
  const { summary, steps, limits, limitsNote } = standard;
  return { summary, steps, limits, limitsNote };
}

export async function loadStandards(content) {
  const [unit, building] = await Promise.all([loadUnitStandard(content), loadBuildingStandard(content)]);
  return { unit, building };
}
