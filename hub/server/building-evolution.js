// How each building of a race grows (T624), for its card in the tech tree: our picture of every
// level, in each style that has art, and the upgrades it sells beside their WBC2 originals.
// The levels of WBC2 are in the catalog already.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { assembledOf, conceptOf, levelOf } from '../public/building-levels.js';
import { usable } from './art-flow.js';
import { mediaUrl, raceArt } from './art.js';
import { loadBuildingStyles, styleOf } from './building-styles.js';

// The building as the match shows it comes first, then the concept in the game camera, then its sheet.
const inGame = file => file.name === 'in-game.png';
const wanted = level => [[assembledOf(level), inGame], [conceptOf(level), inGame], [conceptOf(level), file => file.kind === 'image']];

function levelPicture(art, level) {
  for (const [key, fits] of wanted(level)) {
    const slot = art.slots[key];
    const version = slot?.versions.find(entry => entry.id === slot.approved) ?? usable(slot).at(-1);
    const file = version?.files.find(fits);
    if (file) return { level, image: mediaUrl(art, ...key.split('/'), version.id, file.name), sha: file.sha256 ?? null, approved: version.id === slot.approved };
  }
  return null;
}

function levelsOf(art) {
  const numbers = new Set(Object.keys(art.slots).filter(key => key === conceptOf(levelOf(key)) || key === assembledOf(levelOf(key))).map(levelOf));
  return [...numbers].sort((a, b) => a - b).map(level => levelPicture(art, level)).filter(Boolean);
}

async function gameStyle(content, race, styles) {
  const source = await readFile(join(content, 'art', race, 'style.json'), 'utf8').catch(() => '{}');
  try { return JSON.parse(source).gameStyle ?? styles[0]?.id; } catch { return styles[0]?.id; }
}

// { buildings: { <WBC2 code or catalog id>: { ours: [{ unit, styleName, levels }], upgrades } } }
export async function buildingEvolution({ content, upgrades }, race) {
  const [{ races }, styles, arts] = await Promise.all([upgrades.overview(race), loadBuildingStyles(content, race), raceArt(content, race)]);
  const shown = await gameStyle(content, race, styles);
  const buildings = {};
  const entry = id => (buildings[id] ??= { ours: [], upgrades: [] });
  for (const { code, items } of races.flatMap(found => found.buildings)) entry(code).upgrades = items;
  const first = art => (styleOf(art, styles) === shown ? 0 : 1);
  for (const art of arts.filter(({ kind }) => kind === 'building').sort((a, b) => first(a) - first(b))) {
    const levels = levelsOf(art);
    if (levels.length) entry(art.unitId ?? art.unit).ours.push({ unit: art.unit, styleName: styles.find(style => style.id === styleOf(art, styles))?.name ?? null, levels });
  }
  return { buildings };
}
