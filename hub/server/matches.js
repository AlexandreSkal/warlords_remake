// Records of matches (T279), written by the game (Game/Record/) into
// warlords-media/matches, outside git. Read again only when a file changes.
import { readdir, readFile, stat } from 'node:fs/promises';
import { join } from 'node:path';
import { findings, summary, sumUp } from '../public/match-analysis.js';

const matchId = /^[A-Za-z0-9-]+$/;
const staleAfter = 5 * 60_000; // the game writes every minute of play
const largest = 32 * 1024 * 1024;
const read = new Map(); // file -> { tag, stamp, summary }

const usable = record => record?.format === 'warlords-match' && Array.isArray(record.sides) &&
  Array.isArray(record.samples) && Array.isArray(record.events) && Array.isArray(record.problems);

async function readRecord(folder, id) {
  const file = join(folder, id + '.json');
  const { size, mtimeMs } = await stat(file);
  if (size > largest) throw new Error('Too large');
  const record = JSON.parse(await readFile(file, 'utf8'));
  if (!usable(record)) throw new Error('Not a match');
  return { ...record, id, stale: Date.now() - mtimeMs > staleAfter };
}

async function readSummary(folder, id) {
  const file = join(folder, id + '.json');
  const { size, mtimeMs } = await stat(file);
  const tag = size + '-' + mtimeMs + '-' + (Date.now() - mtimeMs > staleAfter);
  if (read.get(file)?.tag !== tag) read.set(file, { tag, summary: summary(await readRecord(folder, id)) });
  return read.get(file).summary;
}

export async function loadMatches(folder) {
  const names = await readdir(folder).catch(error => {
    if (error.code === 'ENOENT') return [];
    throw error;
  });
  const found = { matches: [], batches: [], broken: [] };
  for (const name of names.filter(entry => entry.endsWith('.json') && matchId.test(entry.slice(0, -5))).sort().reverse()) {
    try {
      found.matches.push(await readSummary(folder, name.slice(0, -5)));
    } catch {
      found.broken.push(name);
    }
  }
  const batches = Map.groupBy(found.matches.filter(({ batch }) => batch), ({ batch }) => batch);
  found.batches = [...batches].map(([name, matches]) => ({ name, kind: matches[0].kind, build: matches[0].build, started: matches.at(-1).started, ...sumUp(matches) }));
  return found;
}

export async function loadMatch(folder, id) {
  if (!matchId.test(id)) return null;
  try {
    const record = await readRecord(folder, id);
    return { ...record, state: summary(record).state, findings: findings(record) };
  } catch {
    return null;
  }
}

export const matchPicture = pathname => /^\/match-pictures\/([A-Za-z0-9-]+\.png)$/.exec(pathname)?.[1] ?? null;

export async function matchesRoute(response, pathname, { folder, json, serve }) {
  if (pathname === '/api/matches') {
    json(response, 200, await loadMatches(folder));
    return true;
  }
  if (pathname.startsWith('/api/matches/')) {
    const record = await loadMatch(folder, pathname.slice('/api/matches/'.length));
    json(response, record ? 200 : 404, record ?? { error: 'Match not found' });
    return true;
  }
  const picture = matchPicture(pathname);
  if (!picture) return false;
  const file = join(folder, picture);
  if (await stat(file).then(entry => entry.isFile(), () => false)) await serve(response, file, 'image/png');
  else json(response, 404, { error: 'Picture not found' });
  return true;
}
