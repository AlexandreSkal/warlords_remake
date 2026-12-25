// The styles (skins) the buildings of a race can have (T369): `buildingStyles` in
// content/art/<race>/style.json, the original first. The art of a building says its
// `style`; the same building in another style is art of its own, with its own steps.
import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { raceArt } from './art.js';

const filled = value => typeof value === 'string' && value.trim() !== '';
const clean = value => String(value ?? '').trim().replace(/\s+/g, ' ').toLowerCase();
export const sameName = (a, b) => clean(a) !== '' && clean(a) === clean(b);

export const validStyles = list => Array.isArray(list) && list.length > 0
  && list.every(style => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(style?.id ?? '') && filled(style.name) && filled(style.summary))
  && new Set(list.map(style => style.id)).size === list.length;

// None when the race has no style file; a broken one is reported by race-style.js.
export async function loadBuildingStyles(content, race) {
  const source = await readFile(join(content, 'art', race, 'style.json'), 'utf8').catch(error => {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return '{}';
    throw error;
  });
  try {
    const { buildingStyles } = JSON.parse(source);
    return validStyles(buildingStyles) ? buildingStyles : [];
  } catch {
    return [];
  }
}

export async function allBuildingStyles(content) {
  const races = await readdir(join(content, 'art'), { withFileTypes: true }).catch(() => []);
  const found = await Promise.all(races.filter(entry => entry.isDirectory()).map(async ({ name }) => [name, await loadBuildingStyles(content, name)]));
  return Object.fromEntries(found.filter(([, styles]) => styles.length));
}

// The style of a building; one that does not say it has the first.
export const styleOf = (art, styles) => (art.kind === 'building' ? art.style ?? styles[0]?.id ?? null : null);

// The same building, whatever its style: one catalog entry, or one name.
export const sameBuilding = (a, b) => a.kind === 'building' && b.kind === 'building'
  && (a.unitId && b.unitId ? a.unitId === b.unitId : sameName(a.name, b.name));

// What a run needs to stay in the style, or null for a race without styles.
export async function styleOrders(content, art) {
  const styles = await loadBuildingStyles(content, art.race);
  const style = styles.find(entry => entry.id === styleOf(art, styles));
  if (!style) return null;
  const others = (await raceArt(content, art.race)).filter(other => other.kind === 'building' && other.unit !== art.unit);
  const nameOf = other => styles.find(entry => entry.id === styleOf(other, styles))?.name ?? other.style;
  return {
    ...style,
    follow: others.filter(other => styleOf(other, styles) === style.id && Object.keys(other.slots).some(key => key.startsWith('concept/')))
      .map(other => other.race + '/' + other.unit),
    elsewhere: others.filter(other => sameBuilding(art, other)).map(other => ({ art: other.race + '/' + other.unit, style: nameOf(other) })),
  };
}
