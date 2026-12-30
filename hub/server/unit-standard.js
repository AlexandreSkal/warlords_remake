// The standard every unit in the game must follow, and what the units in the
// Unreal project miss (T153). content/art/unit-standard.json is the rule,
// content/art/unreal-units.json what ue_unit_audit.py found in Unreal.
import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { loadShared } from './shared-parts.js';

const count = value => value.toLocaleString('en-US');

const round = (value, digits) => Number(value.toFixed(digits));

// The speed of a unit in the match, from content/mechanics/move-speed.json (T324):
// `steps` holds the milliseconds a cell takes at Speed 0, 1, 2... As WarPace in Unreal.
function paceOf(steps, cellCm, speed) {
  const held = Math.min(Math.max(speed, 0), steps.length - 1);
  const under = Math.floor(held);
  const next = steps[Math.min(under + 1, steps.length - 1)];
  return cellCm * 1000 / (steps[under] + (next - steps[under]) * (held - under));
}

// The Speed that walks at `pace` cm/s, held inside the table.
function speedOf(steps, cellCm, pace) {
  const time = cellCm * 1000 / pace;
  const over = steps.findIndex(ms => ms <= time);
  if (over === 0) return 0;
  if (over < 0) return steps.length - 1;
  return over - (time - steps[over]) / (steps[over - 1] - steps[over]);
}

// Which clip a unit moves with at its balance speed, and the Speeds each clip
// fits (T189); null for a clip that fits none. Null when the audit has no numbers.
// The game picks the clip the same way: the one whose own speed is nearest.
function movementOf({ cellCm, slowest, fastest }, { walkSpeed, gaits }, speed, steps) {
  if (!(walkSpeed > 0) || !gaits?.length || !gaits.every(gait => gait.speed > 0)) return null;
  const pace = paceOf(steps, cellCm, speed);
  const away = gait => Math.abs(Math.log(pace / gait.speed));
  const nearest = gaits.reduce((best, gait) => (away(gait) < away(best) ? gait : best));
  const rate = pace / nearest.speed;
  const [least, most] = [0, steps.length - 1].map(end => paceOf(steps, cellCm, end));
  const span = gait => {
    if (gait.speed * fastest < least || gait.speed * slowest > most) return { from: null, to: null };
    const [from, to] = [slowest, fastest].map(times => round(speedOf(steps, cellCm, gait.speed * times), 1));
    return { from, to };
  };
  return {
    speed, needs: Math.round(pace), moves: walkSpeed, clip: nearest.clip, rate: round(rate, 2),
    fits: rate >= slowest - 1e-9 && rate <= fastest + 1e-9,
    gaits: gaits.map(gait => ({ ...gait, ...span(gait) })),
  };
}

function checkMovement(rule, unit, speed, steps, report) {
  if (!(speed > 0)) {
    report('animation', 'No balance speed for this unit, so its animation cannot be checked.');
    return null;
  }
  if (!steps?.length) {
    report('animation', 'No walking speeds in mechanics/move-speed.json, so its animation cannot be checked.');
    return null;
  }
  const movement = movementOf(rule, unit, speed, steps);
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
  if (Math.abs(moves - needs) > 1) report('unreal', `It moves at ${moves} cm/s in Unreal, the balance speed ${speed} asks for ${needs}: import it again.`);
  return movement;
}

// `speeds`: balance speed by art ("race/unit"); `steps`: see paceOf.
// `heroArt`: bodies of heroes, which hold their weapon as a piece of its own (`heroLimits`).
export function checkUnits({ limits: common, heroLimits, heroArt = [], art, movement: rule }, { units }, speeds = {}, steps = null) {
  return units.map(unit => {
    const limits = heroArt.includes(art[unit.blueprint]) ? { ...common, ...heroLimits } : common;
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
    const movement = rule && mine ? checkMovement(rule, unit, speeds[mine], steps, report) : null;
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

// Art is named as its unit in the balance (dwarf-runner) or by its WBC2 id (aaeg), the unit's `reference`.
// A body of a hero has no sheet of its own: it moves as the hero of its race that has one.
async function balanceSpeeds(content, art, bodies) {
  const folder = join(content, 'balance/units');
  const files = await readdir(folder).catch(error => { if (error.code === 'ENOENT') return []; throw error; });
  const units = await Promise.all(files.filter(file => file.endsWith('.json')).map(async file => ({ ...await readJson(join(folder, file)), file })));
  const pointsOf = name => (units.find(unit => unit.file === name + '.json') ?? units.find(unit => unit.reference?.toLowerCase() === name))?.stats?.speed;
  const speedOfArt = key => pointsOf(key.split('/')[1]);
  const ofHero = key => bodies.find(race => race.includes(key))?.map(speedOfArt).find(Number.isFinite);
  return Object.fromEntries(Object.values(art).map(key => [key, speedOfArt(key) ?? ofHero(key)]));
}

// The bodies of the heroes, a list of "race/unit" for each race.
async function loadHeroBodies(content) {
  const names = await readdir(join(content, 'art')).catch(error => { if (error.code === 'ENOENT') return []; throw error; });
  // A broken style file is reported by race-style.js.
  return Promise.all(names.filter(name => !name.includes('.')).map(async race => {
    const style = await readJson(join(content, 'art', race, 'style.json')).catch(() => null);
    return Array.isArray(style?.heroBodies) ? style.heroBodies.map(body => race + '/' + body?.art) : [];
  }));
}

// Who takes over buildings (T608): the units with the rule `conversion`, by the name and the WBC2 id their
// art may have, and the bodies of the heroes as "race/unit".
async function loadConverters(content, bodies) {
  const names = async folder => (await readdir(join(content, folder)).catch(error => { if (error.code === 'ENOENT') return []; throw error; }));
  const units = await Promise.all((await names('balance/units')).filter(file => file.endsWith('.json')).map(file => readJson(join(content, 'balance/units', file))));
  return [...units.filter(unit => unit?.rules?.some(rule => rule.mechanic === 'conversion')).flatMap(unit => [unit.id, unit.reference?.toLowerCase()]), ...bodies.flat()].filter(Boolean);
}

// The twelve heroes of WBC2, four of them without a balance sheet; ATHX is a Titan. Others have `hero` in their name.
const heroCode = /^a[abdefhkmouvw]hx$/;
const heroName = /(^|-)hero(-|$)/;
export const converts = (standard, art) => (art.kind ?? 'unit') === 'unit'
  && [art.unit, art.unitId, art.race + '/' + art.unit].some(name => name && (standard.converters?.includes(name) || heroCode.test(name) || heroName.test(name)));

async function walkingSteps(content) {
  const mechanic = await readJson(join(content, 'mechanics/move-speed.json'));
  return mechanic?.tables.find(table => table.id === 'step')?.rows.map(row => row[1]) ?? null;
}

// Null when the content has no standard.
export async function loadUnitStandard(content) {
  const standard = await readJson(join(content, 'art/unit-standard.json'));
  if (!standard) return null;
  const audit = await readJson(join(content, 'art/unreal-units.json'));
  const { summary, steps, limits, limitsNote, heroes, movement, converting } = standard;
  const bodies = await loadHeroBodies(content);
  return { summary, steps, limits, limitsNote, heroes, movement, converting, converters: await loadConverters(content, bodies), audited: audit?.audited ?? null,
    units: audit ? checkUnits({ ...standard, heroArt: bodies.flat() }, audit, ...await Promise.all([balanceSpeeds(content, standard.art, bodies), walkingSteps(content)])) : [] };
}

// The steps and limits of buildings (T173), or null. They are not audited in Unreal yet.
export async function loadBuildingStandard(content) {
  const standard = await readJson(join(content, 'art/building-standard.json'));
  if (!standard) return null;
  const { summary, steps, levels, limits, limitsNote } = standard;
  return { summary, steps, levels, limits, limitsNote };
}

// `screen`: the steps of a screen of the game (T538). `shared`: what units and buildings have in common (T645).
export async function loadStandards(content) {
  const [unit, building, screen, shared] = await Promise.all([loadUnitStandard(content), loadBuildingStandard(content), readJson(join(content, 'art/screen-standard.json')), loadShared(content)]);
  return { unit: unit && { ...unit, shared }, building: building && { ...building, shared }, screen };
}
