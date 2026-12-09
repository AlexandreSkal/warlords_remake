import { lstat, mkdir, readdir, readFile, unlink, writeFile } from 'node:fs/promises';
import { basename, dirname, extname, join, posix, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { loadReference, readFeedback, referenceFiles, writeJson } from '../server/files.js';
import { referenceKey } from '../server/reference-keys.js';

const { values } = parseArgs({ options: {
  'dry-run': { type: 'boolean' },
  content: { type: 'string' },
  reference: { type: 'string' },
} });
const root = resolve(values.content ?? fileURLToPath(new URL('../../content/', import.meta.url)));
const slug = /^[a-z0-9-]+$/;
const defaultDamage = 'Formula and inputs are pending.';
const migratedDamage = new Set();
const writes = new Map();
const assets = new Map();
const removals = new Set();
const messages = [];
const redirects = new Map();
const raceWorlds = new Map();

async function safePath(path) {
  let current = root;
  for (const part of path.split('/')) {
    current = join(current, part);
    const info = await lstat(current).catch(error => {
      if (error.code !== 'ENOENT') throw error;
    });
    if (info?.isSymbolicLink()) throw new Error('Symbolic link in migration path: ' + path);
  }
  return current;
}

async function list(path) {
  const directory = await safePath(path);
  return (await readdir(directory, { withFileTypes: true }).catch(error => {
    if (error.code === 'ENOENT') return [];
    throw error;
  })).sort((a, b) => a.name.localeCompare(b.name));
}

async function records(directory) {
  return Promise.all((await list(directory))
    .filter(entry => entry.isFile() && /^[a-z0-9-]+\.json$/.test(entry.name))
    .map(async entry => {
      const id = basename(entry.name, '.json');
      const path = directory + '/' + entry.name;
      const data = JSON.parse((await readFile(await safePath(path), 'utf8')).replace(/^\uFEFF/, ''));
      return { id, path, data };
    }));
}

function relocate(from, to, data) {
  if (writes.has(to)) throw new Error('Multiple migration sources for ' + to);
  writes.set(to, data);
  if (from) {
    redirects.set(from, { path: to, prefix: '' });
    removals.add(from);
    messages.push(from + ' -> ' + to);
  }
}

async function planModel(model, unitFolder) {
  if (!model.split('/').every(part => /^[a-z0-9_-][a-z0-9_. -]*$/i.test(part)) ||
      !/\.(?:glb|gltf)$/i.test(model)) throw new Error('Invalid model path: ' + model);
  const modelName = 'model' + extname(model).toLowerCase();
  async function addAsset(relative, destination) {
    const source = 'models/' + relative;
    const contents = await readFile(await safePath(source));
    if (assets.has(destination) && !assets.get(destination).equals(contents)) {
      throw new Error('Conflicting model assets for ' + destination);
    }
    assets.set(destination, contents);
    removals.add(source);
    messages.push(source + ' -> ' + destination);
    return contents;
  }
  const contents = await addAsset(model, unitFolder + '/' + modelName);
  if (modelName.endsWith('.gltf')) {
    const gltf = JSON.parse(contents.toString('utf8'));
    for (const { uri } of [...(gltf.buffers ?? []), ...(gltf.images ?? [])]) {
      if (!uri || uri.startsWith('data:')) continue;
      const relative = decodeURIComponent(uri);
      if (!relative.split('/').every(part => /^[a-z0-9_-][a-z0-9_. -]*$/i.test(part)) ||
          !/\.(?:bin|png|jpeg|jpg|webp)$/i.test(relative)) throw new Error('Invalid model companion: ' + uri);
      await addAsset(posix.join(posix.dirname(model), relative), unitFolder + '/' + relative);
    }
  }
  return modelName;
}

for (const { id, path, data } of await records('races')) {
  const { worlds, ...race } = data;
  if (worlds !== undefined) messages.push(path + '#worlds removed: ' + JSON.stringify(worlds));
  raceWorlds.set(id, worlds ?? []);
  relocate(path, 'races/' + id + '/race.json', race);
}

for (const entry of await list('units')) {
  if (!entry.isDirectory() || !slug.test(entry.name)) continue;
  for (const { id, path, data } of await records('units/' + entry.name)) {
    const folder = 'races/' + entry.name + '/units/' + id;
    const { damageCalculation, ...unit } = data;
    if (damageCalculation?.trim() && damageCalculation.trim() !== defaultDamage) {
      migratedDamage.add(path);
      unit.notes = [unit.notes, damageCalculation].filter(Boolean).join('\n\n');
    }
    if (unit.model) unit.model = await planModel(unit.model, folder);
    relocate(path, folder + '/unit.json', unit);
  }
}

const worlds = await records('worlds');
if (worlds.length) {
  const regions = [];
  for (const { id, path, data } of worlds) {
    const { maps = [], ...world } = data;
    const homes = [...raceWorlds].filter(([, assigned]) => assigned.includes(id)).map(([race]) => race);
    redirects.set(path, { path: 'world/world.json', prefix: 'regions.' + regions.length });
    removals.add(path);
    messages.push(path + ' -> world/world.json');
    for (let index = 0; index < Math.max(1, maps.length, homes.length); index++) {
      const oldMap = maps[index];
      const mapData = typeof oldMap === 'string' ? { name: oldMap } : oldMap ?? {};
      const mapName = mapData.name ?? world.name;
      const map = (mapData.id ?? mapData.name)?.normalize('NFKD').replace(/\p{Mark}/gu, '').toLowerCase()
        .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || (index ? id + '-' + (index + 1) : id);
      const regionId = index ? id + '-' + (index + 1) : id;
      relocate(null, 'world/maps/' + map + '/map.json', { ...mapData, name: mapName, draft: mapData.draft ?? true });
      regions.push({ ...world, id: regionId, homeRace: homes[index] ?? null, adjacent: [],
        benefit: { kind: 'none', value: 0 }, map });
    }
  }
  const { id, data: { maps, ...world } } = worlds[0];
  relocate(null, 'world/world.json', { ...world, id, regions, victory: { rule: 'control-all' } });
}

const collections = new Map([
  ['content/worlds/', 'content/world/'],
  ['content/models/', 'content/races/'],
]);
const referenceRows = new Map();

async function migratedTarget(target) {
  if (target.legacy) return target;
  const { path, field } = target;
  const destination = redirects.get(path);
  if (destination) {
    let nextField = field;
    if (path.startsWith('units/') && field === 'damageCalculation') {
      nextField = migratedDamage.has(path) ? 'notes' : null;
    }
    if (path.startsWith('races/') && field === 'worlds') nextField = null;
    if (path.startsWith('worlds/')) {
      nextField = field === 'maps' ? 'regions' : field ? destination.prefix + '.' + field : destination.prefix;
    }
    return { ...target, path: destination.path, field: nextField, legacy: { path, field } };
  }
  if (collections.has(path)) return { ...target, path: collections.get(path), legacy: { path, field } };
  const index = /^reverse-engineering\/extracted\/([a-z-]+\.json)#(\d+)$/.exec(path);
  if (!index) return target;
  const dataset = Object.keys(referenceFiles).find(key => referenceFiles[key] === index[1]);
  let key;
  if (values.reference && dataset && dataset !== 'manual') {
    if (!referenceRows.has(dataset)) {
      referenceRows.set(dataset, (await loadReference(resolve(values.reference), dataset)).rows);
    }
    const rows = referenceRows.get(dataset);
    key = referenceKey(dataset, rows[Number(index[2])]);
    if (key && rows.filter(row => referenceKey(dataset, row) === key).length !== 1) key = null;
  }
  return key ? { ...target, path: path.replace(/#\d+$/, '#' + key), legacy: { path, field } }
    : { ...target, unresolved: true, legacy: { path, field } };
}

const feedback = [];
for (const comment of await readFeedback(await safePath('feedback'))) {
  if (!comment.target) continue;
  const target = await migratedTarget(comment.target);
  if (target === comment.target) continue;
  if (!/^[0-9a-f-]{36}$/.test(comment.id)) throw new Error('Invalid feedback id: ' + comment.id);
  feedback.push({ ...comment, target });
  messages.push('feedback/' + comment.id + '.json -> ' + target.path +
    (target.unresolved ? ' (unresolved)' : ''));
}

function jsonBytes(data) {
  return Buffer.from(JSON.stringify(data, null, 2) + '\n');
}

for (const [path, contents] of [...[...writes].map(([path, data]) => [path, jsonBytes(data)]), ...assets]) {
  const file = await safePath(path);
  const existing = await readFile(file).catch(error => {
    if (error.code !== 'ENOENT') throw error;
  });
  if (existing && !existing.equals(contents)) throw new Error('Migration would overwrite ' + path);
}
const shared = await safePath('buildings/shared');
const sharedExists = await lstat(shared).catch(error => {
  if (error.code !== 'ENOENT') throw error;
});
if (!sharedExists) messages.push('Create buildings/shared/');
if (sharedExists && !sharedExists.isDirectory()) throw new Error('Expected buildings/shared/ directory');

if (!values['dry-run'] && messages.length) {
  await mkdir(shared, { recursive: true });
  for (const [path, contents] of assets) {
    const file = join(root, path);
    await mkdir(dirname(file), { recursive: true });
    await writeFile(file, contents, { flag: 'wx' }).catch(async error => {
      if (error.code !== 'EEXIST' || !(await readFile(file)).equals(contents)) throw error;
    });
  }
  for (const [path, data] of writes) await writeJson(join(root, dirname(path)), basename(path), data);
  for (const comment of feedback) await writeJson(join(root, 'feedback'), comment.id + '.json', comment);
  for (const path of removals) await unlink(join(root, path));
}

if (values['dry-run']) console.log('Dry run');
console.log(messages.length ? messages.join('\n') : 'No changes.');
