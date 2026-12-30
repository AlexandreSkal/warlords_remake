// The bodies a player can choose for a hero (T598): `heroBodies` in
// content/art/<race>/style.json, the first one the hero he began with. Each body is art of
// its own, with its own steps; its portraits are option slots of the art `hero-portraits`.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { mediaUrl, readArt } from './art.js';

export const portraitsUnit = 'hero-portraits';
const filled = value => typeof value === 'string' && value.trim() !== '';
const isId = value => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value ?? '');
const once = list => new Set(list).size === list.length;

export const validBodies = list => Array.isArray(list) && list.length > 0
  && list.every(body => isId(body?.id) && isId(body.art) && filled(body.name) && filled(body.summary)
    && Array.isArray(body.portraits) && body.portraits.every(isId))
  && once(list.map(body => body.id)) && once(list.map(body => body.art)) && once(list.flatMap(body => body.portraits));

// None when the race has no style file; a broken one is reported by race-style.js.
async function loadBodies(content, race) {
  const source = await readFile(join(content, 'art', race, 'style.json'), 'utf8').catch(error => {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return '{}';
    throw error;
  });
  try {
    const { heroBodies: bodies } = JSON.parse(source);
    return validBodies(bodies) ? bodies : [];
  } catch {
    return [];
  }
}

// The approved picture of a portrait, else the newest; null when nobody drew it yet.
function portraitOf(art, slot) {
  const entry = art?.slots['concept/' + slot];
  const version = entry?.versions.find(item => item.id === entry.approved) ?? entry?.versions.at(-1);
  const file = version?.files.find(item => item.kind === 'image');
  return file ? { slot, name: entry.title ?? slot, url: mediaUrl(art, 'concept', slot, version.id, file.name) } : null;
}

// Which body this art is, and all bodies of the hero. `body` is null for any other unit.
// The ids must be checked by the caller.
export async function heroBodies(content, { race, unit }) {
  const bodies = await loadBodies(content, race);
  const body = bodies.find(entry => entry.art === unit)?.id ?? null;
  if (!body) return { body: null, bodies: [] };
  const pictures = await readArt(content, { race, unit: portraitsUnit });
  return { body, bodies: await Promise.all(bodies.map(async ({ id, name, summary, art, portraits }) => ({
    id, name, summary, art, made: Boolean(await readArt(content, { race, unit: art })),
    portraits: portraits.map(slot => portraitOf(pictures, slot)).filter(Boolean),
  }))) };
}
