// The pictures of the upgrades (T553): the researches of a building and its next levels, on
// the cards of the match. Each is drawn again from the WBC2 picture, very close to it. The
// steps of one upgrade (Morale I, II, III) share a drawing and differ in the number on it.
// They go into the game as soon as they are made, without an approval (owner, 2026-12-27);
// who does not like one asks for another, and that is a new version as everywhere.
import { mkdir, readdir, readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { howToWork, ownerNote, usable } from './art-flow.js';
import { addFile, mediaUrl, raceArt, readArt } from './art.js';
import { loadBuildingStyles, styleOf } from './building-styles.js';
import { writeJson } from './files.js';
import { cardFile, publishUpgrade, upgradeStage, writeCard } from './upgrade-publish.js';

// Loaded when a card is drawn: the server starts without it.
const loadSharp = async () => (await import('sharp')).default;
const fail = (status, message) => Object.assign(new Error(message), { status });
const font = fileURLToPath(new URL('../../content/ui/fonts/WarlordsSC-Bold.ttf', import.meta.url));
const size = 256; // as the other pictures of the cards
const drawingFile = 'drawing.webp';
const romans = { i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6, vii: 7, viii: 8, ix: 9 };

// "Weaponsmith (II)" is weaponsmith-2, as in content/balance.
export const upgradeId = name => name.toLowerCase().replace(/\(([ivx]+)\)/, (all, roman) => String(romans[roman] ?? roman))
  .replace(/['’]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

async function json(file, otherwise) {
  try {
    return JSON.parse(await readFile(file, 'utf8'));
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return otherwise;
    throw error;
  }
}

// The picture with its number, high on the left: on a card the name and the price lie over the
// low corner WBC2 uses, and the count over the other high one.
export async function drawCard(drawing, number) {
  const sharp = await loadSharp();
  const picture = sharp(drawing).resize(size, size, { fit: 'cover' }).removeAlpha();
  if (number === null) return picture.png().toBuffer();
  const [radius, middle] = [size * 0.13, size * 0.16];
  const circle = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="' + size + '" height="' + size + '"><circle cx="' + middle + '" cy="' + middle + '" r="' + radius
    + '" fill="#120d08" fill-opacity="0.78" stroke="#f3e3b4" stroke-width="' + size * 0.018 + '"/></svg>');
  const digit = await sharp({ text: { text: '<span foreground="#fff6dc">' + number + '</span>', font: 'Warlords SC Bold', fontfile: font, rgba: true, height: Math.round(size * 0.15), width: size } }).png().toBuffer();
  const { width, height } = await sharp(digit).metadata();
  return picture.composite([{ input: circle }, { input: digit, left: Math.round(middle - width / 2), top: Math.round(middle - height / 2) }]).png().toBuffer();
}

// A WBC2 picture as numbers, without its frame and the number low on the right: races have the
// same picture under another code, in another frame, or another picture under the same code.
async function shapeOf(file) {
  const sharp = await loadSharp();
  const pixels = await sharp(file).flatten({ background: '#000' }).resize(48, 48, { fit: 'fill' }).extract({ left: 6, top: 6, width: 36, height: 28 }).raw().toBuffer();
  const mean = pixels.reduce((sum, value) => sum + value, 0) / pixels.length;
  const spread = Math.sqrt(pixels.reduce((sum, value) => sum + (value - mean) ** 2, 0) / pixels.length) || 1;
  return Array.from(pixels, value => (value - mean) / spread);
}
const samePicture = (a, b) => a.reduce((sum, value, index) => sum + value * b[index], 0) / a.length > 0.9;

// The library (T625): drawings for buildings without art of their own, one for every race that
// has the picture. { drawings: { <race>-<code>: { title, file | from, uses: { race: [codes] } } } }
const libraryPath = 'ui/upgrade-drawings';
const libraryFile = 'drawings.json';

export function createUpgrades({ content, media, reference }) {
  // { rows, ids }: the upgrades of WBC2, made by build_upgrades.py, and what our game calls them.
  async function load() {
    const [rows, files] = await Promise.all([json(join(reference, 'upgrades.json'), []),
      readdir(join(content, 'balance/buildings')).catch(error => { if (error.code === 'ENOENT') return []; throw error; })]);
    const ids = {};
    for (const file of files.filter(name => name.endsWith('.json'))) {
      const { race, buildings = [] } = await json(join(content, 'balance/buildings', file), {});
      for (const { id, researches = [], levels = [] } of buildings) {
        for (const research of researches) ids[race + '/' + research.code] = { id: research.id, name: research.name, effect: research.effect };
        for (const { level, code } of levels) if (level > 1) ids[race + '/' + code] = { id: id + '-level-' + level };
      }
    }
    const { drawings = {} } = await json(join(content, libraryPath, libraryFile), {});
    const shared = new Set(Object.values(drawings).flatMap(({ uses }) => Object.entries(uses).flatMap(([race, codes]) => codes.map(code => race + '/' + code))));
    return { rows, ids, shared, drawings };
  }

  // One building of a race. `slot` is where its art is; `id` is what the match looks for.
  // A next level is not named level-2, which would be art of that level (building-levels.js).
  const itemsOf = ({ rows, ids, shared }, race, code) => rows.filter(row => row.race === race && row.building?.toLowerCase() === code).map(row => {
    const own = ids[race + '/' + row.code];
    return { code: row.code, id: own?.id ?? upgradeId(row.name), name: own?.name ?? row.name, effect: own?.effect ?? null, number: row.number, drawing: row.drawing,
      slot: upgradeStage + '/' + (row.code.startsWith('B') ? 'to-level-' + row.number : own?.id ?? upgradeId(row.name)), original: '/reference-assets/' + row.icon, icon: row.icon,
      shared: shared.has(race + '/' + row.drawing) ? '/ui-pictures/' + race + '/' + (own?.id ?? upgradeId(row.name)) + '.png' : null };
  });

  // The match shows one style of a building; the same building in another has no cards of its own.
  async function onCards(art) {
    const styles = await loadBuildingStyles(content, art.race);
    if (!styles.length) return true;
    const { gameStyle } = await json(join(content, 'art', art.race, 'style.json'), {});
    return styleOf(art, styles) === (gameStyle ?? styles[0].id);
  }

  function withArt(item, art) {
    const slot = art?.slots[item.slot];
    const latest = usable(slot).at(-1);
    const { drawing, icon, shared, ...shown } = item;
    return { ...shown, same: drawing, version: latest?.id ?? null, state: slot?.status === 'retake' ? 'retake' : latest || shared ? 'done' : 'todo',
      image: latest?.files.some(file => file.name === cardFile) ? mediaUrl(art, ...item.slot.split('/'), latest.id, cardFile) : latest ? null : shared };
  }

  const summary = items => ({ state: items.some(item => item.state === 'todo') ? 'todo' : items.some(item => item.state === 'retake') ? 'retake' : 'done',
    made: items.filter(item => item.state !== 'todo').length, total: items.length, items });

  // null for what has no upgrades, else { state: todo | retake | done, made, total, items }.
  async function stateOf(art, loaded) {
    if (art.kind !== 'building' || !art.unitId) return null;
    const items = itemsOf(loaded ?? await load(), art.race, art.unitId);
    return items.length && await onCards(art) ? summary(items.map(item => withArt(item, art))) : null;
  }

  // Every building of every race with upgrades, or of `only` one, with art or without.
  async function overview(only = null) {
    const [loaded, records] = await Promise.all([load(), json(join(reference, 'buildings.json'), [])]);
    const names = new Map(records.map(({ code, name }) => [String(code).toLowerCase(), String(name).replace(/ \d+$/, '')]));
    const races = [];
    for (const race of new Set(loaded.rows.map(row => row.race).filter(race => !only || race === only))) {
      const buildings = [];
      const all = (await raceArt(content, race)).filter(art => art.kind === 'building');
      for (const code of new Set(loaded.rows.filter(row => row.race === race && row.building).map(row => row.building.toLowerCase()))) {
        let art = null;
        for (const entry of all) if (entry.unitId === code && await onCards(entry)) art = entry;
        buildings.push({ code, unit: art?.unit ?? null, name: art?.name ?? names.get(code) ?? code.toUpperCase(), ...summary(itemsOf(loaded, race, code).map(item => withArt(item, art))) });
      }
      races.push({ id: race, made: buildings.reduce((sum, { made }) => sum + made, 0), total: buildings.reduce((sum, { total }) => sum + total, 0), buildings });
    }
    return { races };
  }

  // Puts one drawing on every step of its upgrade and into the game, or on `only` this step (T590). Returns the slots.
  async function add({ race, unit, slot, drawing, only = false, author = 'agent', note = '', tool = {} }) {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this building.');
    const items = art.unitId ? itemsOf(await load(), race, art.unitId) : [];
    const chosen = items.find(item => item.slot === slot || item.slot === upgradeStage + '/' + slot);
    if (!chosen) throw fail(404, art.name + ' has no upgrade ' + slot + '.');
    if (!await onCards(art)) throw fail(409, 'The match shows ' + art.name + ' in another style.');
    const sharp = await loadSharp();
    const { width, height } = await sharp(drawing).metadata().catch(() => { throw fail(400, 'This is not a picture.'); });
    if (Math.min(width, height) < size || Math.abs(width - height) > 0.05 * width) throw fail(400, 'The drawing must be a square of at least ' + size + ' px.');
    const large = await sharp(drawing).removeAlpha().resize(1024, 1024, { fit: 'cover', withoutEnlargement: true }).webp({ quality: 90 }).toBuffer();
    const done = [];
    for (const item of items.filter(entry => only ? entry === chosen : entry.drawing === chosen.drawing)) {
      const [stage, name] = item.slot.split('/');
      const target = { race, unit, stage, slot: name, author };
      const added = await addFile({ content, media }, { ...target, name: cardFile, data: [await drawCard(drawing, item.number)], title: item.name.slice(0, 60), note, tool: { ...tool, upgrade: { id: item.id, code: item.code } } });
      const version = added.slots[item.slot].versions.at(-1).id;
      const { slots } = await addFile({ content, media }, { ...target, name: drawingFile, data: [large], version });
      await publishUpgrade(content, race, join(content, 'art', race, unit), item.slot, slots[item.slot].versions.at(-1));
      done.push({ slot: item.slot, version, id: item.id });
    }
    return done;
  }

  // Puts one drawing (a picture, or `from`: the race/building/upgrade/slot that has it) in the library and on the
  // cards of every race with the same WBC2 picture, or of `only` these races. What a building has of its own stays.
  async function share({ race, code, drawing = null, from = null, title = '', races = null, tool = {} }) {
    const loaded = await load();
    const chosen = loaded.rows.find(row => row.race === race && row.code === code);
    if (!chosen) throw fail(404, race + ' has no upgrade ' + code + '.');
    const id = race + '-' + chosen.drawing.toLowerCase();
    const sharp = await loadSharp();
    let source = {};
    if (from) {
      const [fromRace, unit, stage, slot] = from.split('/');
      const latest = usable((await readArt(content, { race: fromRace, unit }))?.slots[stage + '/' + slot]).findLast(version => version.files.some(file => file.name === drawingFile));
      if (!latest) throw fail(404, 'No drawing at ' + from + '.');
      source = { from: [from, latest.id, drawingFile].join('/') };
      drawing = await readFile(join(content, 'art', source.from));
    }
    const { width, height } = await sharp(drawing).metadata().catch(() => { throw fail(400, 'This is not a picture.'); });
    if (Math.min(width, height) < size || Math.abs(width - height) > 0.05 * width) throw fail(400, 'The drawing must be a square of at least ' + size + ' px.');
    // One icon of each drawing of each race is enough: its steps differ only in the number.
    const firsts = loaded.rows.filter(row => row.building && row.code === row.drawing && (!races || races.includes(row.race)));
    const wanted = await shapeOf(join(reference, chosen.icon));
    const uses = {};
    for (const row of firsts) if (samePicture(wanted, await shapeOf(join(reference, row.icon)))) (uses[row.race] ??= []).push(row.drawing);
    if (!from) {
      const folder = join(content, libraryPath);
      await mkdir(folder, { recursive: true });
      source = { file: id + '.webp' };
      await writeFile(join(folder, source.file), await sharp(drawing).removeAlpha().resize(1024, 1024, { fit: 'cover', withoutEnlargement: true }).webp({ quality: 90 }).toBuffer());
    }
    await writeJson(join(content, libraryPath), libraryFile, { format: 'warlords-upgrade-drawings', version: 1, drawings: { ...loaded.drawings, [id]: { title: title || chosen.name, ...source, uses, ...(Object.keys(tool).length ? { tool } : {}) } } });
    const placed = [];
    for (const entry of (await overview()).races.filter(found => uses[found.id])) {
      for (const item of entry.buildings.flatMap(building => building.items)) {
        if (!uses[entry.id].includes(item.same) || item.version) continue;
        await writeCard(content, entry.id, item.id, await drawCard(drawing, item.number));
        placed.push({ race: entry.id, id: item.id });
      }
    }
    return placed;
  }

  return { load, stateOf, overview, add, share };
}

const method = 'Follow "The pictures of the upgrades" in `art/pipeline/README.md`: `node hub/server/upgrade-cli.js list <race> <building>` says what is missing and gives the WBC2 picture of each; `art/pipeline/tools/draw_upgrade.sh` draws one; `upgrade-cli.js add` puts it on every step that shares the drawing and into the game.';

// Said to the run that makes the concept of a building, so its upgrades come along.
export const upgradesAlong = art => 'In the same run, after the concept, also draw the pictures of the upgrades of this building that are missing, for the cards of the match. ' + method.replaceAll('<race> <building>', art.race + ' ' + art.unit)
  + ' They need no approval. If the image limit is reached, the concept comes first: say in the summary which pictures are left.';

export const upgradeRule = art => 'This is the picture of an upgrade on the cards of the match. ' + method.replaceAll('<race> <building>', art.race + ' ' + art.unit) + ' It stays close to the WBC2 picture, except where the owner\'s note says otherwise.';

// The prompt of a run that draws what is missing.
export function buildUpgradesPrompt(art, state, note) {
  const missing = state.items.filter(item => item.state !== 'done');
  return [
    art.name + ' (' + art.race + '), pictures of its upgrades',
    '',
    'The owner pressed a button in the Warlords Hub for the upgrades of `' + art.race + '/' + art.unit + '`. This is an owner request.',
    '',
    'Goal: draw the pictures of these upgrades again, very faithful to the WBC2 ones: ' + missing.map(item => item.name + ' (`' + item.slot + '`)').join(', ') + '.',
    method.replaceAll('<race> <building>', art.race + ' ' + art.unit),
    'They go into the game at once, without an approval (owner, 2026-12-27). Look at each beside its original before you add it.',
    ownerNote(note),
    '',
    ...howToWork(art, { extra: 'These pictures are a track beside the art flow: mark no art step. Another run may be working on this building now: touch only its `upgrade/` slots and `content/ui/pictures/' + art.race + '/`, and do not commit the files of that run.' }),
  ].filter((line, index, all) => line || all[index - 1]).join('\n');
}
