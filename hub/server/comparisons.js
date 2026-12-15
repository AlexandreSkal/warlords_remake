import { lstat, readFile, realpath, stat } from 'node:fs/promises';
import { join } from 'node:path';
import { loadReference, writeJson } from './files.js';
import { referenceKey } from './reference-keys.js';

const entityDatasets = [
  [/^races\/[a-z0-9-]+\/(?:race|hero)\.json$/, 'hero-races'],
  [/^races\/[a-z0-9-]+\/units\/[a-z0-9-]+\/unit\.json$/, 'units'],
  [/^(?:races\/[a-z0-9-]+\/buildings|buildings\/shared)\/[a-z0-9-]+\/building\.json$/, 'buildings'],
  [/^heroes\/classes\/[a-z0-9-]+\/class\.json$/, 'hero-classes'],
  [/^heroes\/professions\/[a-z0-9-]+\.json$/, 'hero-classes'],
  [/^heroes\/abilities\/[a-z0-9-]+\.json$/, 'hero-abilities'],
  [/^heroes\/skills\/[a-z0-9-]+\.json$/, 'hero-skills'],
  [/^heroes\/items\/[a-z0-9-]+\/item\.json$/, 'items'],
  [/^magic\/[a-z0-9-]+\/(?:school|spells\/[a-z0-9-]+\/spell)\.json$/, 'spells'],
];

const filename = 'comparisons.json';
let pendingWrite = Promise.resolve();

async function entityDataset(content, path) {
  const dataset = typeof path === 'string' && entityDatasets.find(([pattern]) => pattern.test(path))?.[1];
  if (!dataset) return null;
  try {
    const file = join(await realpath(content), path);
    return await realpath(file) === file && (await lstat(file)).isFile() ? dataset : null;
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return null;
    throw error;
  }
}

async function readComparisons(directory) {
  const file = join(directory, filename);
  try {
    if (!(await lstat(file)).isFile()) throw new Error('Invalid comparisons file');
    const pairs = JSON.parse(await readFile(file, 'utf8'));
    if (!pairs || typeof pairs !== 'object' || Array.isArray(pairs) ||
        !Object.values(pairs).every(entries => Array.isArray(entries) && entries.every(entry => typeof entry === 'string'))) {
      throw new Error('Invalid comparisons file');
    }
    return pairs;
  } catch (error) {
    if (error.code === 'ENOENT') return {};
    throw error;
  }
}

async function orphanedComparisons(directory, content, reference) {
  const root = await stat(content).catch(error => {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return null;
    throw error;
  });
  if (!root?.isDirectory()) {
    throw Object.assign(new Error('Content is unavailable.'), { status: 503 });
  }
  const comparisons = await readComparisons(directory);
  const keysByDataset = new Map();
  const missingDatasets = new Set();
  const orphaned = [];
  for (const [path, pairs] of Object.entries(comparisons)) {
    const dataset = await entityDataset(content, path);
    if (dataset && !keysByDataset.has(dataset) && !missingDatasets.has(dataset)) {
      const result = await loadReference(reference, dataset);
      if (result?.readError) throw new Error('Could not read reference dataset: ' + dataset);
      if (result.missing) {
        missingDatasets.add(dataset);
        continue;
      }
      const keys = new Set((result?.rows ?? []).map(row => referenceKey(dataset, row))
        .filter(key => key !== null).map(key => dataset + ':' + key));
      keysByDataset.set(dataset, keys);
    }
    if (missingDatasets.has(dataset)) continue;
    for (const pair of new Set(pairs)) {
      if (!keysByDataset.get(dataset)?.has(pair)) orphaned.push({ path, pair });
    }
  }
  return { pairs: orphaned, missingDatasets: [...missingDatasets].sort() };
}

export async function comparisonsRoute(request, response, pathname, searchParams, { body, json, content, reference, directory }) {
  if (pathname !== '/api/comparisons' || !['GET', 'POST'].includes(request.method)) return false;
  if (request.method === 'GET' && searchParams.has('orphaned') && !searchParams.has('path')) {
    json(response, 200, await orphanedComparisons(directory, content, reference));
    return true;
  }
  const input = request.method === 'POST' ? await body(request) : { path: searchParams.get('path') };
  const { path, add, remove } = input ?? {};
  const dataset = await entityDataset(content, path);
  const invalid = () => json(response, 400, { error: 'Choose an existing entity and a reference record from its dataset.' });
  const removing = request.method === 'POST' && typeof path === 'string' &&
    typeof remove === 'string' && add === undefined;
  if (!dataset && !removing) {
    invalid();
    return true;
  }
  if (request.method === 'GET') {
    const comparisons = await readComparisons(directory);
    json(response, 200, Object.hasOwn(comparisons, path) ? comparisons[path] : []);
    return true;
  }
  if (typeof add === 'string' && remove === undefined && add.startsWith(dataset + ':')) {
    const key = add.slice(dataset.length + 1);
    const rows = (await loadReference(reference, dataset))?.rows ?? [];
    if (rows.filter(row => referenceKey(dataset, row) === key).length !== 1) {
      invalid();
      return true;
    }
  } else if (typeof remove !== 'string' || add !== undefined) {
    invalid();
    return true;
  }
  const write = pendingWrite.then(async () => {
    if (await realpath(directory) !== directory) throw new Error('Invalid comparisons directory');
    const comparisons = await readComparisons(directory);
    const current = Object.hasOwn(comparisons, path) ? comparisons[path] : [];
    if (removing && !current.includes(remove)) return current;
    const next = add === undefined ? current.filter(pair => pair !== remove) : [...new Set([...current, add])];
    if (next.length) comparisons[path] = next;
    else delete comparisons[path];
    const sorted = Object.fromEntries(Object.keys(comparisons).sort()
      .map(key => [key, comparisons[key].sort()]));
    await writeJson(directory, filename, sorted);
    return next;
  });
  pendingWrite = write.catch(() => {});
  json(response, 200, await write);
  return true;
}
