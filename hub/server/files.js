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

const taskFilename = /^(T\d+)-[A-Za-z0-9-]+\.md$/;
export const taskCategories = ['Todo by user', 'Working', 'Open', 'Closed'];
const taskStatuses = new Set(['todo', 'in-progress', 'review', 'changes', 'blocked', 'done']);

function taskValue(raw) {
  // A quoted value may contain a literal hash, including in owner instructions.
  const value = raw.replace(/"(?:\\.|[^"\\])*"|'(?:''|[^'])*'|#.*/g,
    match => match.startsWith('#') ? '' : match).trim();
  if (value.startsWith('"')) return JSON.parse(value);
  if (/^'.*'$/.test(value)) return value.slice(1, -1).replaceAll("''", "'");
  if (value.startsWith('[')) {
    if (!value.endsWith(']')) throw new Error('Unclosed list');
    const list = value.slice(1, -1).trim();
    return list ? list.split(',').map(item => item.trim()) : [];
  }
  if (value === 'true' || value === 'false') return value === 'true';
  return value;
}

async function readTask(root, name, id) {
  const source = await readFile(join(root, name), 'utf8');
  const match = /^\uFEFF?---[ \t]*\r?\n([\s\S]*?)^---[ \t]*(?:\r?\n|$)/m.exec(source);
  const frontMatter = Object.create(null);
  let error;
  if (match?.index === 0) {
    for (const line of match[1].split(/\r?\n/)) {
      if (!line.trim() || line.trimStart().startsWith('#')) continue;
      const field = /^([a-z][a-z0-9_]*):[ \t]*(.*)$/i.exec(line);
      if (!field || Object.hasOwn(frontMatter, field[1])) {
        error = 'Malformed front matter';
        continue;
      }
      try {
        frontMatter[field[1]] = taskValue(field[2]);
      } catch {
        error = 'Malformed front matter';
      }
    }
  } else {
    error = 'Missing or unclosed front matter';
  }
  if (frontMatter.id !== id || typeof frontMatter.title !== 'string' ||
      !frontMatter.title || !taskStatuses.has(frontMatter.status)) {
    error ??= 'Invalid or missing task metadata';
  }
  return { frontMatter, body: match?.index === 0 ? source.slice(match[0].length) : source, error };
}

async function taskFiles(root) {
  return (await entries(root))
    .filter(file => file.isFile() && taskFilename.test(file.name))
    .map(file => ({ name: file.name, id: taskFilename.exec(file.name)[1] }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

function taskCategory({ status, waiting_on, needs_owner_approval }) {
  if (status === 'done') return 'Closed';
  if (waiting_on === 'owner' || (status === 'review' && needs_owner_approval === true)) return 'Todo by user';
  if (status === 'in-progress' || status === 'review') return 'Working';
  return 'Open';
}

export async function loadTasks(root) {
  const tasks = await Promise.all((await taskFiles(root)).map(async ({ name, id }) => {
    const { frontMatter, error } = await readTask(root, name, id);
    const { title, status, implementer, depends_on, owner_action } = frontMatter;
    return {
      id,
      title: typeof title === 'string' && title ? title : name.slice(0, -3),
      status: typeof status === 'string' ? status : '',
      category: taskCategory(frontMatter),
      implementer: typeof implementer === 'string' ? implementer : '',
      depends_on: Array.isArray(depends_on) ? depends_on : [],
      owner_action: typeof owner_action === 'string' ? owner_action : '',
      ...(error && { error }),
    };
  }));
  return tasks.sort((a, b) => taskCategories.indexOf(a.category) - taskCategories.indexOf(b.category) ||
    a.id.localeCompare(b.id, 'en', { numeric: true }));
}

export async function loadTask(root, id) {
  if (!/^T\d+$/.test(id)) return null;
  const file = (await taskFiles(root)).find(task => task.id === id);
  return file ? readTask(root, file.name, id) : null;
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
