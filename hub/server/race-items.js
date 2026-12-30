// What a whole race is made of (T654): its units, heroes and buildings, and the backgrounds of
// its panels. What another race made already, or makes for all of them, is the same item.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { artName, artSlug } from '../public/art-compare.js';
import { keyOf, loadManifests, loadUnits, namesOf } from './shared-parts.js';

const isKeep = record => /^bk/.test(record.id);
// WBC2 has a record for each size of the walls; they are one building.
const isSize = record => /^bw[gen][12]$/.test(record.id);
const isWall = record => /^bw[gen]0$/.test(record.id);

// In the order to start them: { key, race, unit, name, kind, unitId, exists, after }. `after` is the
// key of the item it is made from or looks like, until that one has what is needed.
export async function raceItems(content, catalog) {
  const [units, manifests, groups] = await Promise.all([loadUnits(content), loadManifests(content),
    readFile(join(content, 'art/shared-parts.json'), 'utf8').then(text => JSON.parse(text).groups, error => { if (error.code === 'ENOENT') return []; throw error; })]);
  const race = catalog.id;
  const artOf = (codes, building) => {
    const mine = manifests.filter(art => art.kind !== 'screen' && (art.kind === 'building') === building && namesOf(art).some(name => codes.includes(name)));
    return mine.find(art => art.race === race) ?? mine[0];
  };
  const item = (art, unit, name, kind, unitId, codes) => ({ key: art ? keyOf(art) : race + '/' + unit, race: art?.race ?? race, unit: art?.unit ?? unit, name, kind, unitId, exists: Boolean(art), codes, art });

  const mine = units.filter(unit => unit.race === race || unit.races?.includes(race));
  const known = new Set();
  const people = catalog.units.map(record => {
    const unit = units.find(entry => entry.id === record.id || entry.reference?.toLowerCase() === record.id);
    if (unit) known.add(unit.id);
    const codes = [record.id, unit?.id].filter(Boolean);
    const name = artName(record);
    return item(artOf(codes, false), unit?.id ?? artSlug(name), name, undefined, record.id, codes);
  });
  // The catalog leaves out who is not trained, as a hero.
  for (const unit of mine.filter(({ id }) => !known.has(id))) {
    const codes = [unit.id, unit.reference?.toLowerCase()].filter(Boolean);
    people.push(item(artOf(codes, false), unit.id, unit.name, undefined, codes.at(-1), codes));
  }
  const buildings = catalog.buildings.filter(record => !isSize(record)).map(record => {
    const name = isWall(record) ? 'Walls' : artName(record);
    return { ...item(artOf([record.id], true), artSlug(name), name, 'building', record.id, [record.id]), keep: isKeep(record) };
  });
  const all = [...people, ...buildings];

  const has = (key, slot) => Boolean(manifests.find(art => keyOf(art) === key)?.slots?.[slot]?.approved);
  const keep = buildings.find(entry => entry.keep);
  // All buildings of a race look like one base, so the Keep says how.
  const look = keep && !has(keep.key, 'concept/character') ? keep.key : null;
  for (const entry of all) {
    entry.after = entry.kind === 'building' && entry !== keep && !entry.exists ? look : null;
    for (const { base, uses } of groups) {
      const use = uses.find(({ unit, building, how }) => how !== 'motion' && entry.codes.includes(building ?? unit));
      const first = use && base && all.find(({ key }) => key === base.art);
      if (first && first !== entry && !has(base.art, base.slot)) {
        entry.after = first.key;
        first.first = true;
      }
    }
  }
  const panels = manifests.find(art => art.race === race && art.unit === 'hud-panels');
  all.push({ key: race + '/hud-panels', race, unit: 'hud-panels', name: catalog.name + ': panel backgrounds', kind: 'screen', exists: Boolean(panels), after: look });
  const rank = entry => (entry.keep ? 0 : entry.first ? 1 : 2);
  // Two records of the race may be one art.
  return all.filter((entry, index) => all.findIndex(({ key }) => key === entry.key) === index).sort((a, b) => rank(a) - rank(b))
    .map(({ key, race: owner, unit, name, kind, unitId, exists, after }) => ({ key, race: owner, unit, name, kind, unitId, exists, after }));
}
