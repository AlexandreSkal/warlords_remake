import { lstat, readdir, readFile, realpath } from 'node:fs/promises';
import { extname, join } from 'node:path';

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
  const heroAsset = /^\/model-assets\/races\/([a-z0-9-]+)\/([^/]+)$/.exec(pathname);
  if (heroAsset) {
    const [, race, encoded] = heroAsset;
    const name = decodeURIComponent(encoded);
    const type = modelTypes[extname(name).toLowerCase()];
    if (type && /^[a-z0-9_-][a-z0-9_. -]*$/i.test(name)) {
      const root = await realpath(content);
      const directory = 'races/' + race + '/';
      const hero = await record(root, directory + 'hero.json', race);
      const file = hero?.model && await inside(root, directory + name);
      if (file && (await lstat(file)).isFile()) {
        await serve(response, file, type);
        return true;
      }
    }
    json(response, 404, { error: 'Race hero model asset not found' });
    return true;
  }
  const itemPicture = /^\/model-assets\/heroes\/items\/([a-z0-9-]+)\/picture\.jpg$/.exec(pathname);
  if (itemPicture) {
    const file = await inside(await realpath(content), 'heroes/items/' + itemPicture[1] + '/picture.jpg');
    if (file && (await lstat(file)).isFile()) await serve(response, file, modelTypes['.jpg']);
    else json(response, 404, { error: 'Item picture not found' });
    return true;
  }
  const schoolRoute = /^\/api\/hero-magic\/schools\/([a-z0-9-]+)$/.exec(pathname);
  if (schoolRoute) {
    const root = await realpath(content);
    const id = schoolRoute[1];
    const directory = 'magic/' + id;
    const school = await record(root, directory + '/school.json', id);
    const spells = school ? await collection(root, directory + '/spells', 'spell.json') : [];
    json(response, 200, { school, spells });
    return true;
  }
  if (pathname === '/api/hero-magic/schools') {
    const root = await realpath(content);
    const [rules, schools] = await Promise.all([
      record(root, 'systems/magic.json', 'magic'),
      collection(root, 'magic', 'school.json'),
    ]);
    json(response, 200, { rules, schools });
    return true;
  }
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
