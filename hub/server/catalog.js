import { readFile } from 'node:fs/promises';
import { loadManualRows } from './files.js';
import { join } from 'node:path';

const slug = name => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/-$/, '');
const belongs = (row, race) => row.races?.includes(race);
const valid = row => row?.name && /^[a-z0-9-]+$/i.test(row.code ?? '');

// Buildings nobody builds and that train nobody: the mines (T231), the ones that
// give quests (T234), the guardians and the spider eggs (T237), what spells summon (T238, T240). The prices in the
// data are not shown. The start of the code finds them, in this order. They are in
// Common, or in `race`. `name` is for the Pyramid and the guardians: the data calls these golems, as
// the units of the Dark Dwarves, and the manual guardians.
const mine = resource => ({ tier: 'M', notes: 'Gives ' + resource + '. Found on the map and converted, not built.' });
const quest = { tier: 'Q', notes: 'Heroes receive quests here. Found on the map, not built.' };
const pyramid = { tier: 'Q', name: 'Pyramid', notes: 'WBC2 lists it with the quest buildings but has no quest for it. Found on the map, not built.' }; // T253
const guardian = name => ({ tier: 'G', name, notes: 'A statue that shoots bolts of energy. Summoned by magic or placed on the map, not built.' });
const eggs = { tier: 'E', race: 'Dark Elves', notes: 'Laid by the Queen Spider in the units she kills, not built. They hatch into Spiders.' };
const summoned = (what, magic) => ({ tier: 'S', notes: what + ' Summoned by ' + magic + ' magic for some minutes, not built.' });
const places = { BRG: mine('gold'), BRS: mine('stone'), BRM: mine('metal'), BRC: mine('crystal'), BMSH: quest, BZMA: quest, BZPY: pyramid,
  BWGC: guardian('Clay Guardian'), BWGS: guardian('Stone Guardian'), BWGI: guardian('Iron Guardian'), BMEG: eggs,
  BWIC: summoned('A section of wall.', 'Ice'), BWBR: summoned('A bramble that blocks the way.', 'Nature'),
  BMBP: summoned('Undead raised near it come with more experience.', 'Necromancy'),
  BMCP: summoned('Creatures summoned near it come with more experience.', 'Summoning') };
const placeKey = row => (/^(?:BR[GSMC](?=\d$)|BMSH$|BZMA$|BZPY$|BWG[CSI]$|BMEG$|BWIC$|BWBR$|BMBP$|BMCP$)/i.exec(row.code)?.[0] ?? '').toUpperCase();

function item(row, designs) {
  const { code, name, icon, portrait, sheet, hits, combat, speed, damage } = row;
  const design = designs.find(d => [slug(name), slug(code)].includes(d.id));
  return { id: design?.id ?? slug(code), name: design?.name ?? name, code, icon, portrait, sheet,
    manualIndex: row.manual_index, notes: design?.description, hits, combat, speed, damage };
}

export function catalog(trees, buildings, units, designs = {}) {
  const warnings = [];
  const names = trees.map(tree => tree.race);
  // Units in every race mask come from neutral temples, not from a race.
  const shared = row => names.length > 1 && names.every(race => belongs(row, race));

  function build({ id, name, race, rows, tiers = new Map(), tier, owner }) {
    const local = kind => (designs[kind] ?? []).filter(d => d.race === id ||
      (kind === 'buildings' && !d.race && owner?.sharedBuildings?.includes(d.id)));
    const roster = new Map();
    const groups = new Map();
    function addUnit(row) {
      if (!roster.has(row.code)) roster.set(row.code, { ...item(row, local('units')), trainedAt: [] });
      return roster.get(row.code);
    }
    for (const row of units.filter(valid)) {
      if (race ? belongs(row, race) && !shared(row) : shared(row)) addUnit(row);
    }
    for (const row of rows) {
      const place = places[placeKey(row)];
      const key = row.upgrade_chain || place?.tier === 'M' ? row.code.slice(0, -1) : row.code;
      const entry = tiers.get(row.code);
      if (!groups.has(key)) {
        const base = item(place?.name ? { ...row, name: place.name } : row, local('buildings'));
        groups.set(key, { ...base, tier: place?.tier ?? tier ?? entry?.tier ?? (/wall/i.test(row.name) ? 'W' : '?'),
          levels: [], trains: [],
          ...(place && !base.notes ? { notes: place.notes } : {}) });
      }
      const building = groups.get(key);
      const { cost_gold, cost_metal, cost_stone, cost_crystal } = row;
      building.levels.push({ code: row.code, level: (row.level ?? 0) + 1, icon: row.icon, hits: row.hits,
        cost: place ? {} : { gold: cost_gold, metal: cost_metal, stone: cost_stone, crystal: cost_crystal } });
      for (const recruit of row.produces ?? []) {
        const matches = units.filter(unit => valid(unit) && unit.name.toLowerCase() === recruit.toLowerCase());
        const candidates = race ? matches.filter(unit => belongs(unit, race)) : [];
        // Shared producers can train units omitted from the race mask.
        const match = candidates.length === 1 ? candidates[0] : matches.length === 1 ? matches[0] : null;
        if (!match) {
          warnings.push({ path: 'buildings.json', message: name + ' / ' + row.name + ' (' + row.code + '): unresolved recruit ' + recruit });
          continue;
        }
        const unit = addUnit(match);
        if (!building.trains.includes(unit.id)) {
          building.trains.push(unit.id);
          unit.trainedAt.push(building.id);
        }
      }
    }
    const records = [...groups.values()];
    return { id, name: owner?.name ?? name, buildings: records, units: [...roster.values()],
      icon: records.find(b => b.code.startsWith('BK') || /palace|keep/i.test(b.name))?.icon };
  }

  const byLevel = (a, b) => (a.level ?? 0) - (b.level ?? 0);
  const races = trees.map(({ race, buildings: entries = [] }) => {
    const id = slug(race);
    const tiers = new Map(entries.map(entry => [entry.code, entry]));
    const rows = buildings.filter(row => valid(row) && (belongs(row, race) || tiers.has(row.code) || places[placeKey(row)]?.race === race)).sort(byLevel);
    return build({ id, name: race, race, rows, tiers, owner: designs.races?.find(d => d.id === id) });
  });
  const temples = buildings.filter(row => valid(row) && !row.races?.length && row.produces?.length).sort(byLevel);
  const order = Object.keys(places);
  const neutral = buildings.filter(row => valid(row) && placeKey(row) && !places[placeKey(row)].race)
    .sort((a, b) => order.indexOf(placeKey(a)) - order.indexOf(placeKey(b)) || byLevel(a, b));
  const common = build({ id: 'common', name: 'Common', rows: [...temples, ...neutral], tier: 'C',
    owner: designs.races?.find(d => d.id === 'common') });
  if (common.buildings.length || common.units.length) {
    common.icon ??= common.buildings[0]?.icon;
    races.push(common);
  }
  return { races, warnings };
}

export async function loadCatalog(root, designs) {
  async function rows(file) {
    try {
      const value = JSON.parse(await readFile(join(root, file + '.json'), 'utf8'));
      return Array.isArray(value) ? value : [];
    } catch { return []; }
  }
  const [trees, buildings, records, sheets] = await Promise.all(['tech-tree','buildings','units-merged','reference-sheets/index'].map(rows));
  // Large pictures for Art compare (T167), made by build_reference_sheets.py.
  const pictures = new Map(sheets.filter(entry => entry?.code).map(({ code, sheet, portrait }) =>
    [code, { ...(sheet ? { sheet: 'sheets/' + sheet } : {}), ...(portrait ? { portrait: 'sheets/' + portrait } : {}) }]));
  const merged = records.map(row => ({ ...row, ...pictures.get(row?.code) }));
  if (merged.length) return catalog(trees, buildings, merged, designs);
  const manual = await loadManualRows(root).catch(() => []);
  return catalog(trees, buildings, manual.map(row => ({
    ...row, code: row.code || 'manual-' + row.manual_index, races: row.races ?? [row.race],
    hits: row.hits ?? row.Hits, combat: row.combat ?? row.Combat,
    speed: row.speed ?? row.Speed, damage: row.damage ?? row.Damage,
  })), designs);
}
