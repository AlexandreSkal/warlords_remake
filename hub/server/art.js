// Unit art pipeline: versioned concept, views, model, rig and animation slots (T129).
// Manifests live in content/art/<race>/<unit>/art.json. Images are stored next to
// them in content; videos, models and other large files go to the media root,
// which stays outside git (owner, 2026-12-22). Versions are never overwritten:
// approving moves a pointer and a request records a note for the next version.
// Deleting (T131) moves the files to <media>/.trash, so nothing is erased.
import { createHash, randomUUID } from 'node:crypto';
import { createReadStream } from 'node:fs';
import { cp, link, lstat, mkdir, open, readdir, readFile, realpath, rename, rm, stat, unlink } from 'node:fs/promises';
import { extname, join, sep } from 'node:path';
import { pipeline } from 'node:stream/promises';
import { approvedStep, artSteps, standardFor, stepProgress } from './art-steps.js';
import { heroBodies } from './hero-bodies.js';
import { allBuildingStyles, loadBuildingStyles, sameBuilding, sameName, styleOf } from './building-styles.js';
import { pictureSlot, publishPicture } from './card-picture.js';
import { writeJson } from './files.js';
import { preview } from './previews.js';
import { loadRaceStyle } from './race-style.js';
import { forever, notModified, revalidate, statTag } from './send.js';
import { loadStandards } from './unit-standard.js';
import { publishUpgrade, upgradeStage } from './upgrade-publish.js';
import { assignCodes, codeGroup, codePattern } from './version-codes.js';

export const stages = ['concept', 'views', 'model', 'rig', 'animation', 'picture', 'upgrade', 'vfx', 'voice'];
export const statuses = ['wip', 'review', 'approved', 'retake'];
export const artKinds = ['unit', 'building', 'screen']; // without a kind it is a unit (T173); a screen of the game (T538)
export const verdicts = ['pass', 'soft_fail', 'hard_fail'];
const kinds = {
  image: ['png', 'jpg', 'jpeg', 'webp'],
  video: ['mp4', 'webm'],
  audio: ['wav', 'mp3', 'ogg'],
  model: ['glb'],
  file: ['fbx', 'blend', 'obj', 'zip', 'pdf', 'json', 'txt', 'md'],
};
const types = {
  png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp',
  mp4: 'video/mp4', webm: 'video/webm',
  wav: 'audio/wav', mp3: 'audio/mpeg', ogg: 'audio/ogg', glb: 'model/gltf-binary',
};
const idPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const versionPattern = /^v\d{3,}$/;
const sourcePattern = /^([a-z]+)\/([a-z0-9]+(?:-[a-z0-9]+)*)@(v\d{3,})$/;
const filePattern = /^[A-Za-z0-9][A-Za-z0-9_.-]{0,119}$/;
const manifestName = 'art.json';
const textLimit = 4000;

const fail = (status, message) => Object.assign(new Error(message), { status });

function extension(name) {
  return extname(name).slice(1).toLowerCase();
}

export function fileKind(name) {
  const ext = extension(name);
  return Object.keys(kinds).find(kind => kinds[kind].includes(ext)) ?? null;
}

function checkId(value, label) {
  if (typeof value !== 'string' || !idPattern.test(value) || value.length > 80) throw fail(400, 'Invalid ' + label + '.');
}

function checkSlot({ race, unit, stage, slot }) {
  checkId(race, 'race');
  checkId(unit, 'unit');
  if (!stages.includes(stage)) throw fail(400, 'Unknown stage. Use ' + stages.join(', ') + '.');
  checkId(slot, 'slot');
}

function text(value, label, { required = false } = {}) {
  if (value === undefined || value === null || value === '') {
    if (required) throw fail(400, 'Provide a ' + label + '.');
    return '';
  }
  if (typeof value !== 'string' || value.length > textLimit) throw fail(400, 'Invalid ' + label + '.');
  return value.trim();
}

function checkVerdict(verdict) {
  if (verdict === undefined || verdict === null) return null;
  if (typeof verdict !== 'object' || !verdicts.includes(verdict.result)) {
    throw fail(400, 'Verdict must be one of ' + verdicts.join(', ') + '.');
  }
  return { result: verdict.result, reason: text(verdict.reason, 'verdict reason') };
}

function checkTool(tool) {
  if (tool === undefined || tool === null) return null;
  if (typeof tool !== 'object' || Array.isArray(tool) || JSON.stringify(tool).length > textLimit) {
    throw fail(400, 'Invalid tool data.');
  }
  return tool;
}

const validTitle = value => typeof value === 'string' && value.trim() !== '' && value.length <= 60;

// The name of a slot for people, like "Barro e Ferro" for option-a (T173).
function checkTitle(value) {
  if (!validTitle(value)) throw fail(400, 'Invalid title. Use up to 60 characters.');
  return value.trim();
}

function checkKind(kind) {
  if (!artKinds.includes(kind)) throw fail(400, 'Unknown kind. Use ' + artKinds.join(', ') + '.');
}

export function validateArt(art) {
  const errors = [];
  if (!art || typeof art !== 'object' || art.format !== 'warlords-art' || art.version !== 1) {
    return ['format must be warlords-art version 1'];
  }
  for (const field of ['race', 'unit']) if (!idPattern.test(art[field] ?? '')) errors.push(field + ' is not a valid id');
  if (typeof art.name !== 'string' || !art.name) errors.push('name is required');
  if (art.kind !== undefined && !artKinds.includes(art.kind)) errors.push('kind must be one of ' + artKinds.join(', '));
  if (art.unitId !== undefined && !idPattern.test(art.unitId ?? '')) errors.push('unitId is not a valid id');
  if (art.style !== undefined && !idPattern.test(art.style ?? '')) errors.push('style is not a valid id');
  if (art.steps !== undefined && (!art.steps || typeof art.steps !== 'object' || Array.isArray(art.steps) ||
      Object.entries(art.steps).some(([id, mark]) => !idPattern.test(id) || typeof mark?.done !== 'string' || typeof mark.by !== 'string' ||
        (mark.concept !== null && !versionPattern.test(mark.concept ?? ''))))) errors.push('steps must hold done, by and concept');
  if (art.auto !== undefined && typeof art.auto?.started !== 'string') errors.push('auto must hold started');
  if (!art.slots || typeof art.slots !== 'object' || Array.isArray(art.slots)) return [...errors, 'slots must be an object'];
  const codes = new Set();
  for (const [key, slot] of Object.entries(art.slots)) {
    const [stage, name, extra] = key.split('/');
    if (!stages.includes(stage) || !idPattern.test(name ?? '') || extra !== undefined) errors.push(key + ': unknown stage or slot name');
    if (!slot || typeof slot !== 'object') {
      errors.push(key + ': slot must be an object');
      continue;
    }
    if (!statuses.includes(slot.status)) errors.push(key + ': status must be one of ' + statuses.join(', '));
    if (slot.title !== undefined && !validTitle(slot.title)) errors.push(key + ': invalid title');
    if (!Array.isArray(slot.versions) || !Array.isArray(slot.requests)) {
      errors.push(key + ': versions and requests must be arrays');
      continue;
    }
    const ids = slot.versions.map(version => version?.id);
    if (ids.some(id => !versionPattern.test(id ?? '')) || new Set(ids).size !== ids.length) errors.push(key + ': version ids must be unique vNNN');
    if (slot.approved !== null && !ids.includes(slot.approved)) errors.push(key + ': approved version ' + slot.approved + ' does not exist');
    for (const version of slot.versions) {
      if (!Array.isArray(version?.files) || version.files.some(file => !filePattern.test(file?.name ?? '') || !fileKind(file.name))) {
        errors.push(key + ' ' + version?.id + ': invalid files');
      }
      if (version?.sources !== undefined && (!Array.isArray(version.sources) ||
          version.sources.some(source => !stages.includes(sourcePattern.exec(source)?.[1])))) {
        errors.push(key + ' ' + version.id + ': invalid sources');
      }
      if (version?.code !== undefined) {
        const code = codeGroup(key) + ' ' + version.code;
        if (!codePattern.test(version.code)) errors.push(key + ' ' + version.id + ': invalid code');
        else if (codes.has(code)) errors.push(key + ' ' + version.id + ': code ' + version.code + ' is used twice');
        codes.add(code);
      }
      if (version?.verdict && !verdicts.includes(version.verdict.result)) errors.push(key + ' ' + version.id + ': invalid verdict');
    }
  }
  return errors;
}

// Resolve <root>/art/<race>/<unit> and refuse any symlink on the way.
async function unitDirectory(root, race, unit, { create = false } = {}) {
  const base = await realpath(root).catch(error => {
    if (error.code === 'ENOENT' && create) return mkdir(root, { recursive: true }).then(() => realpath(root));
    throw error;
  });
  let current = base;
  for (const part of ['art', race, unit]) {
    current = join(current, part);
    const info = await lstat(current).catch(error => {
      if (error.code === 'ENOENT') return null;
      throw error;
    });
    if (info?.isSymbolicLink() || (info && !info.isDirectory())) throw fail(400, 'Art folder is not a plain directory.');
    if (!info) {
      if (!create) return null;
      await mkdir(current);
    }
  }
  return current;
}

async function readManifest(directory) {
  let source;
  try {
    source = await readFile(join(directory, manifestName), 'utf8');
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
  let art;
  try {
    art = JSON.parse(source);
  } catch {
    throw fail(500, 'Art manifest is not valid JSON.');
  }
  const errors = validateArt(art);
  if (errors.length) throw fail(500, 'Invalid art manifest: ' + errors.join('; '));
  return art;
}

export async function readArt(content, { race, unit }) {
  checkId(race, 'race');
  checkId(unit, 'unit');
  const directory = await unitDirectory(content, race, unit);
  return directory && readManifest(directory);
}

// One write at a time per process keeps version numbers unique.
let queue = Promise.resolve();
function serialized(task) {
  const run = queue.then(task);
  queue = run.catch(() => {});
  return run;
}

export async function raceArt(content, race) {
  const units = await realpath(content).then(root => readdir(join(root, 'art', race), { withFileTypes: true })).catch(error => {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return [];
    throw error;
  });
  const found = [];
  for (const entry of units.filter(item => item.isDirectory() && idPattern.test(item.name))) {
    const art = await readArt(content, { race, unit: entry.name }).catch(() => null);
    if (art) found.push(art);
  }
  return found;
}

// Unit pages use catalog ids (adix) while art may use readable ids
// (dwarf-infantry): match the id, a linked unitId, or the same name. With a
// `style`, only the art of that building in that style (T369).
export async function findArt(content, { race, unit, name, style }) {
  const direct = await readArt(content, { race, unit });
  if (direct && !style) return direct;
  const candidates = await raceArt(content, race);
  const found = direct ?? candidates.find(art => art.unitId === unit) ?? candidates.find(art => sameName(art.name, name)) ?? null;
  if (!style || !found) return found;
  const styles = await loadBuildingStyles(content, race);
  return [found, ...candidates].find(art => (art.unit === found.unit || sameBuilding(art, found)) && styleOf(art, styles) === style) ?? null;
}

// Every style a building of the race can have, with the art of this one in it or null.
async function stylesOf(content, { race, unit, name }) {
  const found = await findArt(content, { race, unit, name });
  const styles = found && found.kind !== 'building' ? [] : await loadBuildingStyles(content, race);
  const arts = await Promise.all(styles.map(style => found && findArt(content, { race, unit: found.unit, style: style.id })));
  return { style: found ? styleOf(found, styles) : null, styles: styles.map((style, index) => ({ ...style, art: arts[index]?.unit ?? null })) };
}

async function checkStyle(content, { race, kind, style }) {
  const styles = kind === 'building' ? await loadBuildingStyles(content, race) : [];
  if (style && !styles.some(entry => entry.id === style)) {
    throw fail(400, 'Unknown style for this art. ' + (styles.length ? 'Use ' + styles.map(entry => entry.id).join(', ') + '.' : 'Only buildings of a race with building styles have one.'));
  }
  return { styles, style: style || styles[0]?.id || null };
}

export async function createArt(content, { race, unit, name, unitId, kind, style: wanted }) {
  checkId(race, 'race');
  checkId(unit, 'unit');
  if (unitId !== undefined && unitId !== null && unitId !== '') checkId(unitId, 'unit id');
  if (kind) checkKind(kind);
  const title = text(name, 'name', { required: true });
  if (title.length > 120) throw fail(400, 'Invalid name.');
  return serialized(async () => {
    const { styles, style } = await checkStyle(content, { race, kind, style: wanted });
    const arts = await raceArt(content, race);
    // The same building in another style is not in the way, but its folder is taken (T369).
    const twin = art => style && sameBuilding(art, { kind, unitId, name: title }) && styleOf(art, styles) !== style;
    if (arts.some(art => art.unit === unit && twin(art))) unit += '-' + style;
    const existing = arts.find(art => !twin(art) &&
      (art.unit === unit || sameName(art.name, title) || (unitId && (art.unitId === unitId || art.unit === unitId))));
    if (existing) {
      throw Object.assign(fail(409, title + ' already has art at ' + existing.race + '/' + existing.unit + '.'),
        { existing: { race: existing.race, unit: existing.unit } });
    }
    const directory = await unitDirectory(content, race, unit, { create: true });
    if (await readManifest(directory)) throw fail(409, 'Art for this unit already exists.');
    const art = { format: 'warlords-art', version: 1, race, unit, name: title, ...(kind ? { kind } : {}), ...(unitId ? { unitId } : {}), ...(style ? { style } : {}), slots: {} };
    await writeJson(directory, manifestName, art);
    return art;
  });
}

// Changes what the art is of: a unit or a building, and its catalog entry.
export async function updateArt(content, { race, unit, kind, unitId, style }) {
  if (kind !== undefined) checkKind(kind);
  if (unitId !== undefined) checkId(unitId, 'unit id');
  return serialized(async () => {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    const { slots, steps, ...head } = art;
    const updated = { ...head, ...(kind ? { kind } : {}), ...(unitId ? { unitId } : {}), ...(style ? { style } : {}), slots, ...(steps ? { steps } : {}) };
    if (style) {
      const { styles } = await checkStyle(content, updated);
      const taken = (await raceArt(content, race)).find(other => other.unit !== unit && sameBuilding(other, updated) && styleOf(other, styles) === style);
      if (taken) throw fail(409, art.name + ' already has art in this style at ' + race + '/' + taken.unit + '.');
    }
    await writeJson(await unitDirectory(content, race, unit), manifestName, updated);
    return updated;
  });
}

const refOf = (key, version) => key + '@' + version.id;
const findVersion = (art, ref) => {
  const [key, id] = ref.split('@');
  return art.slots[key]?.versions.find(version => version.id === id);
};
// What a version was made from: the one before it in its slot and its sources in others (T148).
function originsOf(key, version) {
  const based = version.basedOn && Number(version.basedOn.slice(1)) < Number(version.id.slice(1)) ? [key + '@' + version.basedOn] : [];
  return [...based, ...(version.sources ?? [])];
}

// Checks the sources of a version against the manifest: they exist and never lead back to it.
function checkSources(art, sources, target = null) {
  if (sources === undefined || sources === null) return [];
  if (!Array.isArray(sources) || sources.length > 40) throw fail(400, 'Sources must be a list like concept/axe@v001.');
  const unique = [...new Set(sources)];
  for (const source of unique) {
    if (typeof source !== 'string' || !sourcePattern.test(source)) throw fail(400, 'Write a source as stage/slot@vNNN.');
    if (!findVersion(art, source)) throw fail(400, 'Source ' + source + ' does not exist.');
  }
  const seen = new Set();
  const todo = [...unique];
  while (todo.length) {
    const ref = todo.pop();
    if (ref === target) throw fail(409, 'A version cannot come from itself or from what was made from it.');
    const version = !seen.has(ref) && findVersion(art, ref);
    seen.add(ref);
    if (version) todo.push(...originsOf(ref.split('@')[0], version));
  }
  return unique;
}

function setSources(version, sources) {
  if (sources.length) version.sources = sources;
  else delete version.sources;
}

// Before a version goes, what was made from it takes over its origins.
function handOverOrigins(art, key, gone) {
  const ref = refOf(key, gone);
  for (const [otherKey, slot] of Object.entries(art.slots)) {
    for (const version of slot.versions) {
      const own = version.sources ?? [];
      if (version !== gone && otherKey === key && version.basedOn === gone.id) {
        version.basedOn = gone.basedOn;
        setSources(version, [...new Set([...own, ...(gone.sources ?? [])])]);
      } else if (own.includes(ref)) {
        setSources(version, [...new Set(own.flatMap(source => source === ref ? originsOf(key, gone) : [source]))]
          .filter(source => findVersion(art, source)));
      }
    }
  }
}

async function updateSlot(content, input, change) {
  checkSlot(input);
  return await serialized(async () => {
    const directory = await unitDirectory(content, input.race, input.unit);
    const art = directory && await readManifest(directory);
    if (!art) throw fail(404, 'No art for this unit. Create it first.');
    const key = input.stage + '/' + input.slot;
    const slot = art.slots[key] ?? { approved: null, status: 'wip', requests: [], versions: [] };
    await change(slot, { directory, art });
    art.slots[key] = slot;
    assignCodes(art);
    await writeJson(directory, manifestName, art);
    return art;
  });
}

async function writeExclusive(directory, name, data) {
  await mkdir(directory, { recursive: true });
  const target = join(directory, name);
  const temporary = join(directory, '.upload-' + randomUUID());
  const hash = createHash('sha256');
  let size = 0;
  const handle = await open(temporary, 'wx');
  try {
    const source = Buffer.isBuffer(data) ? [data] : data;
    await pipeline(source, async function* (chunks) {
      for await (const chunk of chunks) {
        size += chunk.length;
        hash.update(chunk);
        yield chunk;
      }
    }, handle.createWriteStream());
    // link() fails when the target exists, so a file is never replaced.
    await link(temporary, target).catch(error => {
      if (error.code === 'EEXIST') throw fail(409, 'A file with this name already exists in this version.');
      throw error;
    });
  } finally {
    await handle.close().catch(() => {});
    await unlink(temporary).catch(() => {});
  }
  return { size, sha256: hash.digest('hex') };
}

export async function addFile({ content, media }, input) {
  const { name, data, version } = input;
  if (typeof name !== 'string' || !filePattern.test(name) || !fileKind(name)) {
    throw fail(400, 'Invalid file name or type. Allowed: ' + Object.values(kinds).flat().join(', ') + '.');
  }
  if (version !== undefined && version !== null && version !== '' && !versionPattern.test(version)) throw fail(400, 'Invalid version.');
  const note = text(input.note, 'note');
  const author = text(input.author, 'author') || 'owner';
  const basedOn = input.basedOn ? input.basedOn : null;
  if (basedOn !== null && !versionPattern.test(basedOn)) throw fail(400, 'Invalid base version.');
  const verdict = checkVerdict(input.verdict);
  const title = input.title ? checkTitle(input.title) : null;
  const tool = checkTool(input.tool);
  const kind = fileKind(name);
  const store = kind === 'image' ? 'content' : 'media';
  return updateSlot(content, input, async (slot, { art }) => {
    const sources = checkSources(art, input.sources);
    let target;
    if (version) {
      if (sources.length) throw fail(400, 'Set the sources when the version is created, or link it.');
      target = slot.versions.find(entry => entry.id === version);
      if (!target) throw fail(404, 'Version not found.');
      if (target !== slot.versions.at(-1) || slot.approved === version) {
        throw fail(409, 'Only the latest unapproved version can receive files.');
      }
      if (target.files.some(file => file.name === name)) throw fail(409, 'A file with this name already exists in this version.');
    } else {
      const next = Math.max(0, ...slot.versions.map(entry => Number(entry.id.slice(1)))) + 1;
      target = {
        id: 'v' + String(next).padStart(3, '0'), created: new Date().toISOString(), author, note,
        basedOn, files: [], tool, verdict,
      };
      setSources(target, sources);
    }
    const root = store === 'content' ? content : media;
    const directory = await unitDirectory(root, input.race, input.unit, { create: true });
    const folder = join(directory, input.stage, input.slot, target.id);
    const { size, sha256 } = await writeExclusive(folder, name, data);
    target.files.push({ name, kind, store, size, sha256 });
    if (title) slot.title = title;
    if (!version) {
      slot.versions.push(target);
      slot.status = 'review';
      for (const request of slot.requests) if (!request.closedBy) request.closedBy = target.id;
    }
  });
}

// Gives the codes that are missing in a manifest written before T194.
export async function codeVersions(content, { race, unit }) {
  return serialized(async () => {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    const given = assignCodes(art);
    if (given) await writeJson(await unitDirectory(content, race, unit), manifestName, art);
    return { art, given };
  });
}

export async function titleSlot(content, input) {
  const title = checkTitle(input.title);
  return updateSlot(content, input, async slot => {
    if (!slot.versions.length) throw fail(404, 'Slot not found.');
    slot.title = title;
  });
}

// The owner lets a reviewer agent approve this unit, until that run ends (T650).
export async function setAuto(content, { race, unit, on }) {
  return serialized(async () => {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    const { auto, slots, ...head } = art;
    const updated = { ...head, ...(on ? { auto: { started: new Date().toISOString() } } : {}), slots };
    await writeJson(await unitDirectory(content, race, unit), manifestName, updated);
    return updated;
  });
}

// `by` is empty when the owner approves. The reviewer needs a reason and the owner's
// permission, and is written on the version, so the owner finds what he did not see (T650).
export async function approveVersion(content, input) {
  const by = text(input.by, 'approver');
  if (by && by !== 'reviewer') throw fail(400, 'Only the reviewer approves in the place of the owner.');
  const reason = by ? text(input.reason, 'reason', { required: true }) : '';
  if (!versionPattern.test(input.version ?? '')) throw fail(400, 'Invalid version.');
  return updateSlot(content, input, async (slot, { art, directory }) => {
    if (by && !art.auto) throw fail(409, 'The owner did not press "Do everything" for this unit.');
    const target = slot.versions.find(entry => entry.id === input.version);
    if (!target) throw fail(404, 'Version not found.');
    if (target.verdict?.result === 'hard_fail') throw fail(409, 'A version with a hard failure cannot be approved.');
    // The cards of the game show what the owner approved (T534).
    if (input.stage + '/' + input.slot === pictureSlot) await publishPicture(content, directory, target);
    if (input.stage === upgradeStage) await publishUpgrade(content, input.race, directory, input.stage + '/' + input.slot, target);
    if (by) target.approval = { by, reason, date: new Date().toISOString() };
    else delete target.approval;
    slot.approved = target.id;
    slot.status = 'approved';
  });
}

// Records what a version was made from in other slots; an empty list clears it.
export async function linkVersion(content, input) {
  if (!versionPattern.test(input.version ?? '')) throw fail(400, 'Invalid version.');
  return updateSlot(content, input, async (slot, { art }) => {
    const target = slot.versions.find(entry => entry.id === input.version);
    if (!target) throw fail(404, 'Version not found.');
    setSources(target, checkSources(art, input.sources, refOf(input.stage + '/' + input.slot, target)));
  });
}

export async function requestVersion(content, input) {
  const note = text(input.note, 'note', { required: true });
  const from = input.from || null;
  if (from !== null && !versionPattern.test(from)) throw fail(400, 'Invalid base version.');
  return updateSlot(content, input, async slot => {
    if (from && !slot.versions.some(entry => entry.id === from)) throw fail(404, 'Version not found.');
    const id = 'r' + String(slot.requests.length + 1).padStart(3, '0');
    slot.requests.push({ id, created: new Date().toISOString(), note, from, closedBy: null });
    slot.status = 'retake';
  });
}

// Marks a step of the art flow done, or undoes it with the ones after it (T155).
// Returns the new progress.
export async function setStep(content, { race, unit, step, done = true, by }) {
  const author = text(by, 'author') || 'owner';
  if (typeof done !== 'boolean') throw fail(400, 'Done must be true or false.');
  return serialized(async () => {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    const standard = standardFor(await loadStandards(content), art);
    if (!standard) throw fail(409, 'No unit standard.');
    const { steps, concept } = stepProgress(standard, art);
    const index = steps.findIndex(entry => entry.id === step);
    if (index < 0) throw fail(400, 'Unknown step. Use ' + steps.map(entry => entry.id).join(', ') + '.');
    if (done) {
      const before = steps.slice(0, index).find(entry => entry.state !== 'done');
      if (before) throw fail(409, 'Do "' + before.name + '" first.');
      if (steps[index].state === 'done') throw fail(409, '"' + steps[index].name + '" is already done.');
      if (steps[index].missing.length) throw fail(409, 'Missing: ' + steps[index].missing.join('; ') + '.');
    }
    const marks = { ...art.steps };
    // What came after this step was made from what is being redone.
    for (const entry of steps.slice(index)) delete marks[entry.id];
    if (done) marks[step] = { done: new Date().toISOString(), by: author, concept };
    art.steps = marks;
    await writeJson(await unitDirectory(content, race, unit), manifestName, art);
    return stepProgress(standard, art);
  });
}

// Marks what the owner's decision completed, in order (T371). `through` holds the ids of
// the steps the owner accepted by going on; any other step needs its slots approved.
// Without an art standard nothing is marked. Returns the art.
export async function completeSteps(content, { race, unit, through = [] }) {
  return serialized(async () => {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    const standard = standardFor(await loadStandards(content), art);
    if (!standard) return art;
    let changed = false;
    for (const { id } of standard.steps) {
      const { steps, concept } = stepProgress(standard, art);
      const step = steps.find(entry => entry.id === id);
      if (step.state === 'done') continue;
      if (step.missing.length || !(through.includes(id) || approvedStep(standard, art, id))) break;
      art.steps = { ...art.steps, [id]: { done: new Date().toISOString(), by: 'owner', concept } };
      changed = true;
    }
    if (changed) await writeJson(await unitDirectory(content, race, unit), manifestName, art);
    return art;
  });
}

// Move a folder (if present) under <media>/.trash/<stamp>-<label>/<store>/.
async function toTrash(source, trash, store) {
  const info = await lstat(source).catch(error => {
    if (error.code === 'ENOENT') return null;
    throw error;
  });
  if (!info) return;
  if (info.isSymbolicLink()) throw fail(400, 'Art folder is not a plain directory.');
  const target = join(trash, store);
  await mkdir(trash, { recursive: true });
  await rename(source, target).catch(async error => {
    if (error.code !== 'EXDEV') throw error;
    await cp(source, target, { recursive: true });
    await rm(source, { recursive: true });
  });
}

// Delete a version, a slot (no version) or the whole unit art (no stage).
// Returns the updated manifest, or null when the unit art itself is gone.
export async function deleteArt({ content, media }, input) {
  const { race, unit, stage, slot, version } = input;
  checkId(race, 'race');
  checkId(unit, 'unit');
  if (stage !== undefined) checkSlot(input);
  if (version !== undefined && !versionPattern.test(version)) throw fail(400, 'Invalid version.');
  return serialized(async () => {
    const directory = await unitDirectory(content, race, unit);
    const art = directory && await readManifest(directory);
    if (!art) throw fail(404, 'No art for this unit.');
    const mediaDirectory = await unitDirectory(media, race, unit).catch(error => {
      if (error.code === 'ENOENT') return null;
      throw error;
    });
    const label = [race, unit, stage, slot, version].filter(Boolean).join('-');
    const trash = join(media, '.trash', new Date().toISOString().replace(/[:.]/g, '-') + '-' + randomUUID().slice(0, 8) + '-' + label);
    const move = async parts => {
      await toTrash(join(directory, ...parts), trash, 'content');
      if (mediaDirectory) await toTrash(join(mediaDirectory, ...parts), trash, 'media');
    };
    if (stage === undefined) {
      await move([]);
      return null;
    }
    const key = stage + '/' + slot;
    const target = art.slots[key];
    if (!target) throw fail(404, 'Slot not found.');
    if (version === undefined || (target.versions.length === 1 && target.versions[0].id === version)) {
      if (version !== undefined && target.versions[0].id !== version) throw fail(404, 'Version not found.');
      await move([stage, slot]);
      for (const gone of [...target.versions].reverse()) handOverOrigins(art, key, gone);
      delete art.slots[key];
    } else {
      const index = target.versions.findIndex(entry => entry.id === version);
      if (index < 0) throw fail(404, 'Version not found.');
      await move([stage, slot, version]);
      handOverOrigins(art, key, target.versions[index]);
      target.versions.splice(index, 1);
      if (target.approved === version) {
        target.approved = null;
        target.status = 'review';
      }
      for (const request of target.requests) if (request.closedBy === version) request.closedBy = null;
    }
    await writeJson(directory, manifestName, art);
    return art;
  });
}

export function mediaUrl(art, stage, slot, version, file) {
  return '/art-media/' + [art.race, art.unit, stage, slot, version, file].map(encodeURIComponent).join('/');
}

function styleFields(art, styles) {
  const style = styleOf(art, styles);
  return { style, styleName: styles.find(entry => entry.id === style)?.name ?? style };
}

export async function listArt(content) {
  const base = join(await realpath(content), 'art');
  const races = await readdir(base, { withFileTypes: true }).catch(error => {
    if (error.code === 'ENOENT') return [];
    throw error;
  });
  const standards = await loadStandards(content);
  const styles = await allBuildingStyles(content);
  const entries = [];
  for (const race of races.filter(entry => entry.isDirectory() && idPattern.test(entry.name))) {
    const units = await readdir(join(base, race.name), { withFileTypes: true });
    for (const unit of units.filter(entry => entry.isDirectory() && idPattern.test(entry.name))) {
      let art;
      try {
        art = await readArt(content, { race: race.name, unit: unit.name });
      } catch (error) {
        entries.push({ race: race.name, unit: unit.name, name: unit.name, error: error.message });
        continue;
      }
      if (!art) continue;
      const summary = Object.fromEntries(stages.map(stage => [stage, { slots: 0, approved: 0 }]));
      let openRequests = 0;
      let cover = null;
      for (const [key, slot] of Object.entries(art.slots)) {
        const [stage, name] = key.split('/');
        summary[stage].slots += 1;
        if (slot.approved) summary[stage].approved += 1;
        openRequests += slot.requests.filter(request => !request.closedBy).length;
        // A screen shows what is being chosen; a unit only what was approved.
        const version = slot.versions.find(entry => entry.id === slot.approved) ?? (art.kind === 'screen' ? slot.versions.at(-1) : undefined);
        const image = version?.files.find(file => file.kind === 'image');
        const rank = name === 'character' && art.kind === 'screen' ? -1 : name === 'character' || name.startsWith('option-') ? 0 : name === 'body' ? 1 : 2;
        if (stage === 'concept' && image && (!cover || rank < cover.rank)) {
          cover = { rank, url: mediaUrl(art, stage, name, version.id, image.name), sha: image.sha256 };
        }
      }
      const standard = standardFor(standards, art);
      const progress = standard && stepProgress(standard, art);
      const steps = progress && { done: progress.done, total: progress.total,
        next: progress.steps.find(step => step.id === progress.next)?.name ?? null };
      entries.push({ race: art.race, unit: art.unit, name: art.name, kind: art.kind ?? 'unit', unitId: art.unitId ?? null, ...styleFields(art, styles[art.race] ?? []), stages: summary, openRequests, cover: cover?.url ?? null, coverHash: cover?.sha ?? null, steps });
    }
  }
  return entries.sort((a, b) => a.race.localeCompare(b.race) || a.unit.localeCompare(b.unit));
}

async function serveMedia(request, response, pathname, searchParams, { content, media, json }) {
  const parts = pathname.slice('/art-media/'.length).split('/').map(part => {
    try { return decodeURIComponent(part); } catch { return ''; }
  });
  const notFound = () => json(response, 404, { error: 'Art file not found' });
  if (parts.length !== 6) return notFound();
  const [race, unit, stage, slot, version, name] = parts;
  if (!idPattern.test(race) || !idPattern.test(unit) || !stages.includes(stage) || !idPattern.test(slot) ||
      !versionPattern.test(version) || !filePattern.test(name) || !fileKind(name)) return notFound();
  const root = fileKind(name) === 'image' ? content : media;
  let file;
  try {
    const directory = await unitDirectory(root, race, unit);
    if (!directory) return notFound();
    const expected = join(directory, stage, slot, version, name);
    file = await realpath(expected);
    if (file !== expected || !file.startsWith(directory + sep)) return notFound();
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code) || error.status === 400) return notFound();
    throw error;
  }
  await sendFile(request, response, file, name, searchParams);
}

// Sends one media file, in parts when asked: phones play a film only that way.
export async function sendFile(request, response, file, name, searchParams) {
  // ?w=480 or ?w=light asks for a light copy (T174). ?v= carries the file's hash,
  // so the browser may keep that answer for good.
  const variant = searchParams?.get('w');
  const light = variant ? await preview(file, variant) : null;
  const exact = !variant || light;
  file = light?.file ?? file;
  const ext = extension(name);
  const info = await stat(file);
  const { size } = info;
  const tag = statTag(info);
  const headers = {
    'Content-Type': light?.type ?? types[ext] ?? 'application/octet-stream', 'X-Content-Type-Options': 'nosniff',
    'Accept-Ranges': 'bytes', ETag: tag,
    'Cache-Control': exact && /^[0-9a-f]{8}$/.test(searchParams?.get('v') ?? '') ? forever : revalidate,
  };
  if (notModified(request, tag)) {
    response.writeHead(304, headers);
    return response.end();
  }
  if (!types[ext]) headers['Content-Disposition'] = 'attachment; filename="' + name + '"';
  const range = /^bytes=(\d*)-(\d*)$/.exec(request.headers?.range ?? '');
  let start = 0;
  let end = size - 1;
  let status = 200;
  if (range && (range[1] || range[2])) {
    start = range[1] ? Number(range[1]) : Math.max(0, size - Number(range[2]));
    end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
    if (start > end || start >= size) {
      response.writeHead(416, { 'Content-Range': 'bytes */' + size });
      return response.end();
    }
    status = 206;
    headers['Content-Range'] = 'bytes ' + start + '-' + end + '/' + size;
  }
  headers['Content-Length'] = String(end - start + 1);
  response.writeHead(status, headers);
  if (request.method === 'HEAD' || size === 0) return response.end();
  // Stops reading when the phone leaves the page, and never outruns a slow network.
  await pipeline(createReadStream(file, { start, end }), response).catch(error => {
    if (error.code !== 'ERR_STREAM_PREMATURE_CLOSE') throw error;
  });
}

function limited(request, maxUpload) {
  const declared = Number(request.headers?.['content-length']);
  if (Number.isFinite(declared) && declared > maxUpload) throw fail(413, 'File is too large.');
  let size = 0;
  return (async function* () {
    for await (const chunk of request) {
      size += chunk.length;
      if (size > maxUpload) throw fail(413, 'File is too large.');
      yield chunk;
    }
  })();
}

export async function artRoute(request, response, pathname, searchParams, { body, json, content, media, maxUpload }) {
  if (pathname.startsWith('/art-media/') && ['GET', 'HEAD'].includes(request.method)) {
    await serveMedia(request, response, pathname, searchParams, { content, media, json });
    return true;
  }
  const stepsPath = /^\/api\/art-steps\/([^/]+)\/([^/]+)$/.exec(pathname);
  if (stepsPath && ['GET', 'POST'].includes(request.method)) {
    const [, race, unit] = stepsPath;
    try {
      if (request.method === 'POST') {
        const input = await body(request) ?? {};
        json(response, 200, await setStep(content, { race, unit, step: input.step, done: input.done, by: 'owner' }));
      } else {
        const art = await readArt(content, { race, unit });
        const progress = art && await artSteps(content, art);
        json(response, progress ? 200 : 404, progress ?? { error: 'No art steps for this unit.' });
      }
    } catch (error) {
      if (!error.status) throw error;
      json(response, error.status, { error: error.message });
    }
    return true;
  }
  const stylePath = /^\/api\/art-style\/([^/]+)$/.exec(pathname);
  if (stylePath && request.method === 'GET') {
    try {
      checkId(stylePath[1], 'race');
      const result = await loadRaceStyle(content, stylePath[1]);
      json(response, result ? 200 : 404, result ?? { error: 'No art style for this race.' });
    } catch (error) {
      if (!error.status) throw error;
      json(response, error.status, { error: error.message });
    }
    return true;
  }
  const buildingStyles = /^\/api\/art-styles(?:\/([^/]+)\/([^/]+))?$/.exec(pathname);
  if (buildingStyles && request.method === 'GET') {
    const [, race, unit] = buildingStyles;
    try {
      json(response, 200, race ? await stylesOf(content, { race, unit, name: searchParams.get('name') }) : await allBuildingStyles(content));
    } catch (error) {
      if (!error.status) throw error;
      json(response, error.status, { error: error.message });
    }
    return true;
  }
  const bodies = /^\/api\/hero-bodies\/([^/]+)\/([^/]+)$/.exec(pathname);
  if (bodies && request.method === 'GET') {
    const [, race, unit] = bodies;
    try {
      checkId(race, 'race');
      checkId(unit, 'unit');
      json(response, 200, await heroBodies(content, { race, unit }));
    } catch (error) {
      if (!error.status) throw error;
      json(response, error.status, { error: error.message });
    }
    return true;
  }
  if (pathname !== '/api/art' && !pathname.startsWith('/api/art/')) return false;
  const parts = pathname === '/api/art' ? [] : pathname.slice('/api/art/'.length).split('/');
  try {
    if (request.method === 'GET' && parts.length === 0) {
      json(response, 200, await listArt(content));
    } else if (request.method === 'POST' && parts.length === 0) {
      const input = await body(request);
      json(response, 201, await createArt(content, input ?? {}));
    } else if (request.method === 'DELETE' && [2, 4, 5].includes(parts.length)) {
      const [race, unit, stage, slot, version] = parts;
      const art = await deleteArt({ content, media }, { race, unit, stage, slot, version });
      json(response, 200, art ?? { deleted: race + '/' + unit });
    } else if (request.method === 'GET' && parts.length === 2) {
      const art = await findArt(content, { race: parts[0], unit: parts[1], name: searchParams.get('name'), style: searchParams.get('style') });
      if (art) json(response, 200, art);
      else json(response, 404, { error: 'No art for this unit.' });
    } else if (request.method === 'POST' && parts.length === 5) {
      const [race, unit, stage, slot, action] = parts;
      const target = { race, unit, stage, slot };
      if (action === 'files') {
        const verdict = searchParams.get('verdict');
        const art = await addFile({ content, media }, {
          ...target, name: searchParams.get('name'), version: searchParams.get('version'),
          note: searchParams.get('note') ?? '', author: searchParams.get('author') ?? 'owner',
          basedOn: searchParams.get('basedOn'),
          sources: searchParams.getAll('from'), title: searchParams.get('title'),
          verdict: verdict ? { result: verdict, reason: searchParams.get('reason') ?? '' } : null,
          data: limited(request, maxUpload),
        });
        json(response, 201, art);
      } else if (action === 'approve') {
        await approveVersion(content, { ...target, version: (await body(request))?.version });
        json(response, 200, await completeSteps(content, { race, unit }));
      } else if (action === 'request') {
        const input = await body(request) ?? {};
        json(response, 200, await requestVersion(content, { ...target, note: input.note, from: input.from }));
      } else {
        json(response, 404, { error: 'Not found' });
      }
    } else {
      json(response, 404, { error: 'Not found' });
    }
  } catch (error) {
    if (!error.status) throw error;
    json(response, error.status, { error: error.message, ...(error.existing ? { existing: error.existing } : {}) });
  }
  return true;
}
