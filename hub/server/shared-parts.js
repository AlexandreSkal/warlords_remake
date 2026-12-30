// What characters and buildings share, so that it is made once (T645).
// content/art/shared-parts.json lists the common parts; which civilizations
// have the very same unit comes from `races` in the balance.
import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';

async function readJson(file) {
  try {
    return JSON.parse(await readFile(file, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}
const list = folder => readdir(folder, { withFileTypes: true }).catch(error => { if (error.code === 'ENOENT') return []; throw error; });

export async function loadUnits(content) {
  const folder = join(content, 'balance/units');
  const files = (await list(folder)).map(({ name }) => name).filter(name => name.endsWith('.json')).sort();
  return Promise.all(files.map(name => readJson(join(folder, name))));
}

// Every manifest that can be read; a broken one is reported by the art pages.
export async function loadManifests(content) {
  const base = join(content, 'art');
  const races = (await list(base)).filter(entry => entry.isDirectory());
  const found = await Promise.all(races.map(async ({ name: race }) => Promise.all((await list(join(base, race))).filter(entry => entry.isDirectory())
    .map(async ({ name: unit }) => {
      const art = await readJson(join(base, race, unit, 'art.json')).catch(() => null);
      return art && { ...art, race, unit };
    }))));
  return found.flat().filter(Boolean);
}

export const namesOf = art => [art.unit, art.unitId].filter(Boolean).map(name => name.toLowerCase());
const codesOf = unit => [unit.id, unit.reference?.toLowerCase()].filter(Boolean);
export const keyOf = art => art.race + '/' + art.unit;

// Null when the content has no list.
export async function loadShared(content) {
  const file = await readJson(join(content, 'art/shared-parts.json'));
  if (!file) return null;
  const [units, manifests] = await Promise.all([loadUnits(content), loadManifests(content)]);
  const artOf = (codes, race) => {
    const mine = manifests.filter(art => art.kind !== 'screen' && namesOf(art).some(name => codes.includes(name)));
    const art = mine.find(entry => entry.race === race) ?? mine[0];
    return art ? keyOf(art) : null;
  };
  const stateOf = ({ art, slot }) => {
    const found = manifests.find(entry => keyOf(entry) === art)?.slots?.[slot];
    return !found?.versions?.length ? 'todo' : found.approved ? 'approved' : 'made';
  };
  const use = entry => {
    if (entry.building) return { ...entry, codes: [entry.building], art: artOf([entry.building]) };
    const unit = units.find(({ id }) => id === entry.unit);
    const codes = unit ? codesOf(unit) : [entry.unit];
    return { ...entry, name: unit?.name ?? entry.unit, race: unit?.race ?? null, codes, art: artOf(codes, unit?.race) };
  };
  const groups = file.groups.map(group => ({ ...group, base: group.base ? { ...group.base, state: stateOf(group.base) } : null, uses: group.uses.map(use) }));
  const grouped = new Set(groups.flatMap(group => group.uses.map(entry => entry.unit)));
  const line = unit => ({ unit: unit.id, name: unit.name, race: unit.race, art: artOf(codesOf(unit), unit.race) });
  const same = units.filter(unit => unit.races?.length > 1);
  return {
    summary: file.summary, levels: file.levels, rules: file.rules, groups,
    same: same.map(unit => ({ ...line(unit), races: unit.races })),
    own: units.filter(unit => !same.includes(unit) && !grouped.has(unit.id)).map(line),
    references: Object.fromEntries(same.map(unit => [unit.id, codesOf(unit)])),
  };
}

const states = { todo: 'not made yet', made: 'made, not approved', approved: 'approved' };

// One line for each thing this art shares; empty for a screen or a unit with a model of its own.
export function reuseOf(shared, art) {
  if (!shared || art.kind === 'screen') return [];
  const names = namesOf(art);
  const building = art.kind === 'building';
  const twin = building ? null : shared.same.find(({ unit }) => shared.references[unit].some(code => names.includes(code)));
  const lines = twin ? ['Same unit in ' + twin.races.join(', ') + ': ' + (!twin.art ? 'one art for them all, only the colour of the player changes.'
    : twin.art === keyOf(art) ? 'This art serves them all, only the colour of the player changes.'
      : 'do not make another, use the art `' + twin.art + '`.')] : [];
  for (const { name, summary, base, open, uses } of shared.groups) {
    const mine = uses.find(entry => Boolean(entry.building) === building && entry.codes.some(code => names.includes(code)));
    if (!mine) continue;
    const others = uses.filter(entry => entry !== mine).map(entry => entry.name);
    const level = shared.levels[mine.how];
    lines.push(name + ': ' + level[0].toLowerCase() + level.slice(1) + '. ' + summary
      + (base ? ' Base: `' + base.art + '`, `' + base.slot + '`, ' + states[base.state] + '.' : ' No base chosen yet.')
      + ' Its own: ' + mine.own + '.' + (others.length ? ' Shared with ' + others.join(', ') + '.' : '')
      + (open ? ' Owner decision open: ' + open : ''));
  }
  return lines;
}

// The high detail models that exist, bodies, mounts and loose gear alike (T653). shared-parts.json names what
// is shared on purpose; this finds the sword or the shield nobody put there. The start of one of `words` is enough.
export async function madeParts(content, media, words = []) {
  const wanted = words.map(word => word.toLowerCase());
  const usable = slot => slot?.versions?.filter(version => version.verdict?.result !== 'hard_fail') ?? [];
  const found = [];
  for (const art of await loadManifests(content)) {
    if (art.kind === 'screen') continue;
    for (const [key, slot] of Object.entries(art.slots ?? {})) {
      if (!key.startsWith('model/') || /^model\/(assembled|light|level|stage)/.test(key)) continue;
      const made = usable(slot);
      const version = made.find(({ id }) => id === slot.approved) ?? made.at(-1);
      const model = version?.files.find(file => file.kind === 'model');
      const note = version?.note?.split('\n')[0] ?? '';
      if (!model || (wanted.length && !wanted.some(word => (key + ' ' + (slot.title ?? '') + ' ' + note).toLowerCase().split(/[^a-z0-9]+/).some(text => text.startsWith(word))))) continue;
      const part = key.slice('model/'.length);
      const [seen] = [key, 'views/' + part, 'concept/' + part].flatMap(from => {
        const shown = from === key ? version : usable(art.slots[from]).at(-1);
        const image = shown?.files.find(file => file.kind === 'image');
        return image ? [join(content, 'art', art.race, art.unit, from, shown.id, image.name)] : [];
      });
      found.push({ art: keyOf(art), ref: key + '@' + version.id, approved: slot.approved === version.id, note,
        picture: seen ?? null, model: join(media, 'art', art.race, art.unit, key, version.id, model.name) });
    }
  }
  return found;
}
