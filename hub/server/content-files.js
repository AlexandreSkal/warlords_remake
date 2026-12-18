// Read and save the editable content files (balance units, mechanics,
// attributes). Saves use the sha256 the client read: a mismatch is a 409, the
// check repeats right before the atomic replace, and the previous file is
// copied into the backup folder first.
import { createHash, randomBytes, randomUUID } from 'node:crypto';
import { link, lstat, mkdir, open, readdir, readFile, realpath, rename, unlink, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { editableKinds, editablePath, mechanicCatalog, validateEditable } from '../public/editable.js';

export const saveLimit = 256 * 1024;
const hash = data => createHash('sha256').update(data).digest('hex');
const fail = (status, message, extra = {}) => Object.assign(new Error(message), { status, ...extra });
const refused = () => fail(400, 'This path cannot be edited from the Hub.');
const conflict = () => fail(409, 'This file changed on disk. Your draft is kept. Reload to see the latest version before saving again.');
const queues = new Map();

// Every folder from the content root down must be a real directory, not a link.
async function editableDirectory(content, folder, create) {
  const root = await realpath(content);
  let directory = root;
  for (const part of folder.split('/')) {
    directory = join(directory, part);
    try {
      const entry = await lstat(directory);
      if (entry.isSymbolicLink() || !entry.isDirectory()) throw refused();
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
      if (!create) return null;
      await mkdir(directory);
    }
  }
  return directory;
}

async function target(content, path, create = false) {
  const editable = editablePath(path);
  if (!editable) throw refused();
  const directory = await editableDirectory(content, editableKinds[editable.kind].folder, create);
  if (!directory) return { editable, directory, file: null };
  const file = join(directory, editable.id + '.json');
  try {
    if (!(await lstat(file)).isFile()) throw refused();
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  return { editable, directory, file };
}

async function current(file) {
  try {
    return file ? await readFile(file) : null;
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

// The mechanic catalog read from disk, used to check rule references.
export async function loadMechanicCatalog(content) {
  const files = await readFolder(content, 'mechanics', null);
  return mechanicCatalog(files.map(file => file.document));
}

export async function readContentFile(content, path, catalog = null) {
  const { file } = await target(content, path);
  const data = await current(file);
  if (data === null) throw fail(404, 'File not found');
  let document = null;
  let errors;
  try {
    document = JSON.parse(data.toString('utf8').replace(/^﻿/, ''));
    errors = validateEditable(path, document, { catalog });
  } catch {
    errors = [{ field: '', message: 'Invalid JSON' }];
  }
  return { path, sha256: hash(data), document, errors };
}

async function fileNames(content, folder) {
  const kind = Object.values(editableKinds).find(item => item.folder === folder);
  if (!kind) throw fail(400, 'Unknown folder');
  const directory = await editableDirectory(content, folder, false);
  if (!directory) return [];
  return (await readdir(directory, { withFileTypes: true }))
    .filter(entry => entry.isFile() && editablePath(folder + '/' + entry.name))
    .map(entry => entry.name).sort();
}

// Every file of a folder with its document, sha256 and validation errors.
// Unreadable files are skipped.
async function readFolder(content, folder, catalog) {
  const files = await Promise.all((await fileNames(content, folder)).map(name =>
    readContentFile(content, folder + '/' + name, catalog).catch(() => null)));
  return files.filter(file => file?.document);
}

// Balance sheets, mechanics and attributes in one answer, for the Balance
// table and the unit, mechanic and attribute pages.
export async function balanceData(content) {
  const catalog = await loadMechanicCatalog(content);
  const [units, mechanics, attributes] = await Promise.all(['balance/units', 'mechanics', 'attributes']
    .map(folder => readFolder(content, folder, catalog)));
  return { units, mechanics, attributes };
}

export async function listContentFiles(content, folder) {
  const names = await fileNames(content, folder);
  return Promise.all(names.map(async name => {
    const path = folder + '/' + name;
    const { document, errors } = await readContentFile(content, path).catch(() => ({ errors: [{}] }));
    const item = { path, id: name.slice(0, -5), name: typeof document?.name === 'string' ? document.name : name };
    if (typeof document?.status === 'string') item.status = document.status;
    if (errors.length) item.invalid = true;
    return item;
  }));
}

async function writeAtomically(directory, file, data, beforeReplace, create) {
  const temp = join(directory, '.' + randomBytes(6).toString('hex') + '.tmp');
  try {
    const handle = await open(temp, 'wx', 0o644);
    try {
      await handle.writeFile(data);
      await handle.sync();
    } finally {
      await handle.close();
    }
    await beforeReplace();
    // link() fails if another writer created the file in the meantime.
    if (create) await link(temp, file).catch(error => { throw error.code === 'EEXIST' ? conflict() : error; });
    else await rename(temp, file);
  } finally {
    await unlink(temp).catch(() => {});
  }
}

const backupLimit = Number.parseInt(process.env.HUB_BACKUP_LIMIT ?? '', 10) > 0
  ? Number.parseInt(process.env.HUB_BACKUP_LIMIT, 10) : 1000;
let backupSequence = 0;

// Copies the previous file, then drops the oldest copies past the limit so
// saves from the LAN cannot fill the disk.
async function backup(backups, path, data) {
  await mkdir(backups, { recursive: true, mode: 0o700 });
  const name = new Date().toISOString().replaceAll(':', '-') + '-' +
    String(++backupSequence).padStart(9, '0') + '-' + randomUUID().slice(0, 8) + '-' + path.replaceAll('/', '__');
  await writeFile(join(backups, name), data, { flag: 'wx', mode: 0o600 });
  const copies = (await readdir(backups)).filter(file => /^\d{4}-\d\d-\d\dT.*\.json$/.test(file)).sort();
  await Promise.all(copies.slice(0, -backupLimit).map(file => unlink(join(backups, file)).catch(() => {})));
}

export async function saveContentFile(content, backups, input) {
  if (input === null || typeof input !== 'object' || Array.isArray(input) ||
      Object.keys(input).some(key => !['path', 'sha256', 'document'].includes(key))) {
    throw fail(400, 'Send path, sha256 and document.');
  }
  const { path, sha256, document } = input;
  if (!editablePath(path)) throw refused();
  if (sha256 !== null && (typeof sha256 !== 'string' || !/^[a-f0-9]{64}$/.test(sha256))) {
    throw fail(400, 'Reload the file to get its current sha256.');
  }
  const errors = validateEditable(path, document, { catalog: await loadMechanicCatalog(content) });
  if (errors.length) throw fail(400, 'The file is not valid.', { errors });
  const data = Buffer.from(JSON.stringify(document, null, 2) + '\n');
  if (data.length > saveLimit) throw fail(413, 'Request is too large');
  const create = sha256 === null;
  const matches = bytes => create ? bytes === null : bytes !== null && hash(bytes) === sha256;

  // Saves to the same file run one after another; others re-check on disk.
  const key = path;
  const run = (queues.get(key) ?? Promise.resolve()).catch(() => {}).then(async () => {
    const { directory, file } = await target(content, path, true);
    const before = await current(file);
    if (!matches(before)) throw conflict();
    if (before !== null) await backup(backups, path, before);
    await writeAtomically(directory, file, data, async () => {
      const again = await target(content, path);
      if (again.file !== file || !matches(await current(file))) throw conflict();
    }, create);
  });
  queues.set(key, run);
  try {
    await run;
  } finally {
    if (queues.get(key) === run) queues.delete(key);
  }
  return { status: create ? 201 : 200, result: { path, sha256: hash(data) } };
}

export async function contentFilesRoute(request, response, pathname, searchParams, { body, json, content, backups }) {
  if (pathname === '/api/balance' && request.method === 'GET') {
    json(response, 200, await balanceData(content));
    return true;
  }
  if (pathname === '/api/content-files' && request.method === 'GET') {
    json(response, 200, await listContentFiles(content, searchParams.get('folder')));
    return true;
  }
  if (pathname !== '/api/content-file') return false;
  if (request.method === 'GET') {
    json(response, 200, await readContentFile(content, searchParams.get('path'), await loadMechanicCatalog(content)));
    return true;
  }
  if (request.method !== 'POST') return false;
  try {
    const { status, result } = await saveContentFile(content, backups, await body(request, saveLimit, 'Request is too large'));
    json(response, status, result);
  } catch (error) {
    if (!error.status || error.status === 500) throw error;
    json(response, error.status, { error: error.message, ...(error.errors && { errors: error.errors }) });
  }
  return true;
}
