// The standard every unit in the game must follow, and what the units in the
// Unreal project miss (T153). content/art/unit-standard.json is the rule,
// content/art/unreal-units.json what ue_unit_audit.py found in Unreal.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';

const count = value => value.toLocaleString('en-US');

const round = (value, digits) => Number(value.toFixed(digits));

// Which clip a unit moves with at its balance speed, and the speeds each clip
// fits (T189). Null when the audit has no numbers. The game picks the clip the
// same way: the one whose own speed is nearest.
function movementOf({ cmPerSpeed, slowest, fastest }, { walkSpeed, gaits }, speed) {
  if (!(walkSpeed > 0) || !gaits?.length || !gaits.every(gait => gait.speed > 0)) return null;
  const needs = speed * cmPerSpeed;
  const away = gait => Math.abs(Math.log(needs / gait.speed));
  const nearest = gaits.reduce((best, gait) => (away(gait) < away(best) ? gait : best));
  const rate = needs / nearest.speed;
  return {
    speed, needs, moves: walkSpeed, clip: nearest.clip, rate: round(rate, 2),
    fits: rate >= slowest - 1e-9 && rate <= fastest + 1e-9,
    gaits: gaits.map(gait => ({ ...gait, from: round(gait.speed * slowest / cmPerSpeed, 1), to: round(gait.speed * fastest / cmPerSpeed, 1) })),
  };
}

function checkMovement(rule, unit, speed, report) {
  if (!(speed > 0)) {
    report('animation', 'No balance speed for this unit, so its animation cannot be checked.');
    return null;
  }
  const movement = movementOf(rule, unit, speed);
  if (!movement) {
    report('audit', 'The audit does not say how fast the unit and its clips move.');
    return null;
  }
  const { needs, moves, clip, rate, fits, gaits } = movement;
  if (gaits.length < rule.gaits) report('animation', `Too few ways to move: ${gaits.length} (${gaits.map(gait => gait.clip).join(', ')}), needs ${rule.gaits}.`);
  if (!fits) {
    report('animation', `The animation does not fit the balance speed: speed ${speed} is ${needs} cm/s, the nearest clip (${clip}) covers ${gaits.find(gait => gait.clip === clip).speed}`
      + ` and plays ${rate} times as fast. From ${rule.slowest} to ${rule.fastest} fits. Make a clip near ${needs} cm/s.`);
  }
  if (Math.abs(moves - needs) > 1) report('unreal', `It moves at ${moves} cm/s in Unreal, the balance speed ${speed} asks for ${needs}: change its unit file and import it again.`);
  return movement;
}

// `speeds`: balance speed by art ("race/unit").
export function checkUnits({ limits, art, movement: rule }, { units }, speeds = {}) {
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
    const mine = art[unit.blueprint] ?? null;
    const movement = rule && mine ? checkMovement(rule, unit, speeds[mine], report) : null;
    return { blueprint: unit.blueprint, name: unit.name, art: mine, movement, problems };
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

async function balanceSpeeds(content, art) {
  return Object.fromEntries(await Promise.all(Object.values(art).map(async key =>
    [key, (await readJson(join(content, 'balance/units', key.split('/')[1] + '.json')))?.stats?.speed])));
}

// Null when the content has no standard.
export async function loadUnitStandard(content) {
  const standard = await readJson(join(content, 'art/unit-standard.json'));
  if (!standard) return null;
  const audit = await readJson(join(content, 'art/unreal-units.json'));
  const { summary, steps, limits, limitsNote, heroes, movement } = standard;
  return { summary, steps, limits, limitsNote, heroes, movement, audited: audit?.audited ?? null,
    units: audit ? checkUnits(standard, audit, await balanceSpeeds(content, standard.art)) : [] };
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
