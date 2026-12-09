import { lstat, readdir, readFile, realpath } from 'node:fs/promises';
import { extname, join, sep } from 'node:path';

const idPattern = /^[a-z0-9-]+$/;

async function inside(root, path) {
  const file = join(root, path);
  try {
    return await realpath(file) === file ? file : null;
  } catch (error) {
    if (error.code === 'ENOENT' || error.code === 'ENOTDIR') return null;
    throw error;
  }
}

async function entries(root, directory) {
  const path = await inside(root, directory);
  return path ? (await readdir(path, { withFileTypes: true })).sort((a, b) => a.name.localeCompare(b.name)) : [];
}

async function record(root, path, id) {
  const file = await inside(root, path);
  if (!file || !(await lstat(file)).isFile()) return null;
  const data = JSON.parse((await readFile(file, 'utf8')).replace(/^\uFEFF/, ''));
  return data && typeof data === 'object' && !Array.isArray(data) ? { ...data, id, path } : null;
}

async function collection(root, directory, filename) {
  const paths = (await entries(root, directory)).flatMap(entry => {
    const id = filename ? entry.name : entry.name.slice(0, -5);
    const matches = filename ? entry.isDirectory() : entry.isFile() && entry.name.endsWith('.json');
    return matches && idPattern.test(id) ? [{ id, path: directory + '/' + (filename ? id + '/' + filename : entry.name) }] : [];
  });
  return (await Promise.all(paths.map(({ path, id }) => record(root, path, id)))).filter(Boolean);
}

export async function heroMagicRoute(pathname, { content, response, json, serve, modelTypes }) {
  if (pathname === '/api/hero-magic/heroes') {
    const root = await realpath(content);
    const [rules, professions, classes, abilities, skills, items] = await Promise.all([
      record(root, 'systems/progression.json', 'progression'),
      collection(root, 'heroes/professions'),
      collection(root, 'heroes/classes', 'class.json'),
      collection(root, 'heroes/abilities'),
      collection(root, 'heroes/skills'),
      collection(root, 'heroes/items', 'item.json'),
    ]);
    json(response, 200, { rules, professions, classes, abilities, skills, items });
    return true;
  }
  return false;
}
