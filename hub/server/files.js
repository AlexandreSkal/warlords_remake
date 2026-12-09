import { randomUUID } from 'node:crypto';
import { mkdir, readdir, readFile, rename, unlink, writeFile } from 'node:fs/promises';
import { join } from 'node:path';

export const referenceFiles = {
  manual: 'units.json',
  units: 'units-merged.json',
  buildings: 'buildings.json',
  spells: 'spells.json',
  'hero-classes': 'hero-classes.json',
  'hero-races': 'hero-races.json',
  'hero-abilities': 'hero-abilities.json',
  'hero-skills': 'hero-skills.json',
  items: 'items.json',
};

async function entries(directory) {
  try {
    return await readdir(directory, { withFileTypes: true });
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}

async function readJson(file) {
  return JSON.parse(await readFile(file, 'utf8'));
}

async function records(root, directory) {
  const files = await entries(join(root, directory));
  return Promise.all(files
    .filter(file => file.isFile() && /^[a-z0-9-]+\.json$/.test(file.name))
    .sort((a, b) => a.name.localeCompare(b.name))
    .map(async file => {
      const path = directory + '/' + file.name;
      return { ...await readJson(join(root, path)), id: file.name.slice(0, -5), path };
    }));
}

export async function loadContent(root) {
  const [races, worlds] = await Promise.all([records(root, 'races'), records(root, 'worlds')]);
  const units = (await Promise.all(races.map(async race => (await records(root, 'units/' + race.id))
    .map(unit => ({ ...unit, race: race.id }))))).flat();
  return { races, units, worlds };
}

export async function loadReference(root, key) {
  if (!Object.hasOwn(referenceFiles, key)) return null;
  let rows;
  try {
    rows = await readJson(join(root, referenceFiles[key]));
  } catch (error) {
    if (error.code === 'ENOENT') return { missing: true, rows: [] };
    throw error;
  }
  if (!Array.isArray(rows)) throw new Error('Expected an array in ' + referenceFiles[key]);
  if (key === 'manual') {
    rows = rows.flatMap(group => Array.isArray(group.units)
      ? group.units.map(unit => ({ ...unit, race: group.race }))
      : [group]).map((row, manual_index) => ({ ...row, manual_index }));
    const { rows: units } = await loadReference(root, 'units');
    const matched = new Set();
    for (const unit of units) {
      for (const [race, entry] of Object.entries(unit?.manual_by_race ?? {})) {
        const index = entry?.manual_index;
        const row = Number.isInteger(index) ? rows[index] : undefined;
        if (row && row.name === entry.name && row.race === race) matched.add(index);
      }
    }
    return { missing: false, total: rows.length, rows: rows.filter(row => !matched.has(row.manual_index)) };
  }
  return { missing: false, rows };
}

export async function writeJson(directory, name, value) {
  await mkdir(directory, { recursive: true });
  const temporary = join(directory, '.tmp-' + randomUUID());
  try {
    await writeFile(temporary, JSON.stringify(value, null, 2) + '\n', { flag: 'wx' });
    await rename(temporary, join(directory, name));
  } finally {
    await unlink(temporary).catch(error => { if (error.code !== 'ENOENT') throw error; });
  }
}

export async function readFeedback(directory) {
  const files = await entries(directory);
  const comments = await Promise.all(files
    .filter(file => file.isFile() && /^[0-9a-f-]{36}\.json$/.test(file.name))
    .map(file => readJson(join(directory, file.name))));
  return comments.sort((a, b) => b.createdAt.localeCompare(a.createdAt));
}

export async function addFeedback(directory, { target, text, suggestion }) {
  const id = randomUUID();
  const timestamp = new Date().toISOString();
  const comment = { id, target, text, suggestion, status: 'pending', createdAt: timestamp, updatedAt: timestamp };
  await writeJson(directory, id + '.json', comment);
  return comment;
}
