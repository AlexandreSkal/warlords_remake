import { lstat, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { xpForLevel } from './progression-model.js';

async function readRecord(root, path) {
  const file = join(root, path);
  try {
    if (!(await lstat(file)).isFile()) return null;
    const record = JSON.parse((await readFile(file, 'utf8')).replace(/^\uFEFF/, ''));
    if (!record || typeof record !== 'object' || Array.isArray(record)) {
      throw new SyntaxError('Expected a JSON object');
    }
    return record;
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

function chartPoints({ levelCap, xpCurve }) {
  if (!Number.isSafeInteger(levelCap) || levelCap < 1 ||
      !Number.isFinite(xpCurve?.base) || !Number.isFinite(xpCurve?.growth)) return [];
  const stride = Math.max(1, Math.ceil((levelCap - 1) / 99));
  const points = [];
  for (let level = 1; level < levelCap; level += stride) {
    points.push({ level, xp: xpForLevel(xpCurve, level) });
  }
  points.push({ level: levelCap, xp: xpForLevel(xpCurve, levelCap) });
  return points;
}

export async function systemsRoute(response, pathname, { content, reference, json }) {
  const id = pathname.slice('/api/systems/'.length);
  if (!['combat', 'economy', 'progression', 'combat-reference'].includes(id)) {
    return json(response, 404, { error: 'Unknown system' });
  }
  try {
    if (id === 'combat-reference') {
      return json(response, 200, { record: await readRecord(reference, 'combat.json') });
    }
    const directory = join(content, 'systems');
    const record = (await lstat(directory).catch(error => {
      if (error.code === 'ENOENT') return null;
      throw error;
    }))?.isDirectory() ? await readRecord(directory, id + '.json') : null;
    const xpPoints = id === 'progression' && record ? chartPoints(record) : [];
    return json(response, 200, { record, xpPoints });
  } catch {
    return json(response, 500, { error: 'Could not read system data' });
  }
}
