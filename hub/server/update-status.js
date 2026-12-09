import { constants } from 'node:fs';
import { lstat, open, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { scanAssets } from './assets.js';
import { renderMarkdown } from './files.js';
import { getUpdateStatus } from './update-hook.js';

const playtestId = /^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$/;
const maxNoteBytes = 256 * 1024;
const unquote = text => text.replace(/^(['"])(.*)\1$/, '$2');

async function readPlaytest(directory, id) {
  const path = join(directory, id + '.md');
  const entry = await lstat(path);
  if (!entry.isFile() || entry.size > maxNoteBytes) return null;
  const file = await open(path, constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0));
  try {
    const stat = await file.stat();
    if (!stat.isFile() || stat.ino !== entry.ino || stat.dev !== entry.dev || stat.size > maxNoteBytes) return null;
    const buffer = Buffer.alloc(stat.size);
    const { bytesRead } = await file.read(buffer);
    const source = buffer.toString('utf8', 0, bytesRead).replace(/^\uFEFF/, '');
    const header = /^---[ \t]*\r?\n([\s\S]*?)^---[ \t]*(?:\r?\n|$)/m.exec(source);
    if (header?.index !== 0) return null;
    const value = key => unquote(new RegExp('^' + key + ':[ \\t]*(.*)$', 'm').exec(header[1])?.[1].trim() ?? '');
    const list = key => {
      const text = value(key);
      return /^\[.*\]$/.test(text)
        ? text.slice(1, -1).split(',').map(item => unquote(item.trim())).filter(Boolean)
        : [];
    };
    return {
      id, date: id.slice(0, 10), title: value('title') || id.slice(11).replaceAll('-', ' '),
      build: value('build'), races: list('races'), result: value('result'), decisions: list('decisions'),
      body: source.slice(header[0].length),
    };
  } finally {
    await file.close();
  }
}

async function playtestNotes(directory, id) {
  try {
    if (!(await lstat(directory)).isDirectory()) return [];
    const entries = await readdir(directory, { withFileTypes: true });
    const ids = entries.filter(entry => entry.isFile() && entry.name.endsWith('.md'))
      .map(entry => entry.name.slice(0, -3)).filter(name => playtestId.test(name)).sort().reverse();
    const notes = [];
    for (const name of ids) {
      if (id !== undefined && name !== id) continue;
      const note = await readPlaytest(directory, name).catch(error => {
        if (['ENOENT', 'ELOOP'].includes(error.code)) return null;
        throw error;
      });
      if (note) notes.push(note);
    }
    return notes;
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}

export async function productionRoute(pathname, { content, response, json, searchParams }) {
  const playtests = /^\/api\/playtests(?:\/([^/]+))?$/.exec(pathname);
  if (playtests) {
    const id = playtests[1];
    const notes = await playtestNotes(join(content, 'playtests'), id);
    if (id === undefined) {
      json(response, 200, notes.map(({ body, ...metadata }) => metadata));
    } else if (notes.length) {
      const [{ body, ...metadata }] = notes;
      json(response, 200, { ...metadata, html: renderMarkdown(body).html });
    } else {
      json(response, 404, { error: 'Playtest not found' });
    }
    return true;
  }
  if (pathname === '/api/assets') {
    const race = searchParams.get('race');
    if (race !== null && !/^[a-z0-9-]+$/.test(race)) {
      json(response, 400, { error: 'Invalid race filter' });
    } else {
      json(response, 200, await scanAssets(content, race));
    }
    return true;
  }
  if (pathname !== '/api/update/status') return false;
  json(response, 200, getUpdateStatus());
  return true;
}
