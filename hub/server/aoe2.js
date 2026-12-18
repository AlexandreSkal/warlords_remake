// Reference: AoE2. Rows, icons and the HUD picture come from <reference>/aoe2/, built by
// reverse-engineering/scripts/extract_aoe2.py and ignored by git. HUD regions and the
// WBC2 comparison are hand-written in reverse-engineering/notes/aoe2-ui.json (committed).
import { readFile, realpath, stat } from 'node:fs/promises';
import { join, sep } from 'node:path';

export const aoe2Sections = { units: 'Units', buildings: 'Buildings', techs: 'Technologies', civs: 'Civilisations' };

const iconPath = /^icons\/(?:units|buildings|techs|civs)\/[A-Za-z0-9_-]+\.png$/;
const uiImage = /^[A-Za-z0-9_-]+\.png$/;
const assetPath = /^(?:ui\/[A-Za-z0-9_-]+|icons\/(?:units|buildings|techs|civs)\/[A-Za-z0-9_-]+)\.png$/;
const assetUrl = path => '/reference-assets/aoe2/' + path;
// The WBC2 screen the comparison draws on.
const wbc2Screen = 'hud-hero';

async function isFile(path) {
  try {
    return (await stat(path)).isFile();
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return false;
    throw error;
  }
}

async function readJson(file) {
  try {
    return JSON.parse(await readFile(file, 'utf8'));
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code) || error instanceof SyntaxError) return null;
    throw error;
  }
}

export async function loadAoe2(reference, section) {
  if (!Object.hasOwn(aoe2Sections, section)) throw new Error('Unknown AoE2 section: ' + section);
  const folder = join(reference, 'aoe2');
  const rows = await readJson(join(folder, section + '.json'));
  const manifest = await readJson(join(folder, 'index.json'));
  if (!Array.isArray(rows)) return { rows: [], missing: true, manifest };
  const icons = new Map();
  for (const row of rows) {
    const path = row?.icon;
    if (typeof path === 'string' && iconPath.test(path) && !icons.has(path)) icons.set(path, await isFile(join(folder, path)));
  }
  return {
    rows: rows.filter(row => row && typeof row === 'object')
      .map(row => ({ ...row, icon: icons.get(row.icon) ? assetUrl(row.icon) : null })),
    missing: false,
    manifest,
  };
}

export async function loadAoe2Overview(reference) {
  const manifest = await readJson(join(reference, 'aoe2', 'index.json'));
  return { manifest, missing: manifest === null, sections: aoe2Sections };
}

function regionsById(screens, prefix = false) {
  const regions = new Map();
  for (const screen of screens) {
    for (const { id, label, box } of screen.regions ?? []) {
      regions.set(prefix ? screen.id + '/' + id : id, prefix ? { label, box, screen: screen.id } : { label, box });
    }
  }
  return regions;
}

export async function loadAoe2Ui(notesFile, wbc2NotesFile, reference) {
  const document = JSON.parse(await readFile(notesFile, 'utf8'));
  const wbc2 = JSON.parse(await readFile(wbc2NotesFile, 'utf8'));
  const { width, height } = document.screen;
  const folder = join(reference, 'aoe2', 'ui');
  const image = async name => typeof name === 'string' && uiImage.test(name) && await isFile(join(folder, name))
    ? assetUrl('ui/' + name) : null;
  const screens = [];
  for (const screen of document.screens) {
    const sprites = [];
    for (const name of screen.sprites ?? []) {
      const url = await image(name);
      if (url) sprites.push(url);
    }
    screens.push({
      id: screen.id,
      title: screen.title,
      notes: screen.notes ?? '',
      frame: [0, 0, width, height],
      regions: screen.regions ?? [],
      image: await image(screen.image),
      sprites,
    });
  }
  const aoe2Regions = regionsById(document.screens);
  const wbc2Regions = regionsById(wbc2.screens, true);
  const wbc2Image = join(reference, 'ui', wbc2Screen + '.png');
  return {
    observed: document.observed,
    screen: { width, height },
    screens,
    compare: (document.compare ?? []).map(({ topic, wbc2: left, aoe2: right, note }) => ({
      topic,
      note: note ?? '',
      wbc2: wbc2Regions.get(left) ?? null,
      aoe2: aoe2Regions.get(right) ?? null,
    })),
    captures: document.captures ?? [],
    wbc2: {
      image: await isFile(wbc2Image) ? '/reference-assets/ui/' + wbc2Screen + '.png' : null,
      screen: wbc2.screen,
      id: wbc2Screen,
    },
    missing: screens.every(screen => screen.image === null),
  };
}

// Serves /reference-assets/aoe2/ui/<name>.png and /reference-assets/aoe2/icons/<kind>/<name>.png only.
export async function serveAoe2Asset(response, pathname, { reference, serve, json }) {
  const notFound = () => json(response, 404, { error: 'Image not found' });
  const path = pathname.slice('/reference-assets/aoe2/'.length);
  if (!assetPath.test(path)) return notFound();
  try {
    const root = await realpath(join(reference, 'aoe2'));
    const file = await realpath(join(root, path));
    if (!file.startsWith(root + sep)) return notFound();
    return await serve(response, file, 'image/png');
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return notFound();
    throw error;
  }
}
