// What Art compare can put side by side (T167). No DOM here.

export const maxItems = 4;
export const shows = [['wbc2', 'WBC2 reference'], ['model', '3D model'], ['concept', 'Concept'], ['views', 'Views'],
  ['in-game', 'In game'], ['animation', 'Animation']];
export const kinds = [['units', 'Units'], ['buildings', 'Buildings']];

const clean = value => String(value ?? '').trim().replace(/\s+/g, ' ').toLowerCase();

export const isUnitArt = art => art.kind !== 'screen'; // a screen is in the UI page (T538)
export const kindOf = art => (art.kind === 'building' ? 'buildings' : 'units');

// The name and folder of new art. WBC2 puts the first level in the name of a
// building that grows ("Citadel 1", "Orchold - Level 1"); its art is of the building (T229).
export const artName = ({ name, levels }) => (levels?.length > 1 ? name.replace(/(\s*-)?(\s+level)?\s*(\b1|\(1\))?\s*$/i, '') || name : name);
// The levels of a building that grows, or none (T243).
export const grownLevels = record => (record?.levels?.length > 1 ? record.levels : []);
export const artSlug = name => name.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

// The catalog unit or building (WBC2 reference) that matches this art, or null.
export function catalogUnit(catalog, art) {
  const records = catalog?.races?.find(entry => entry.id === art.race)?.[kindOf(art)] ?? [];
  return records.find(entry => entry.id === art.unitId) ?? records.find(entry => entry.id === art.unit)
    ?? records.find(entry => clean(entry.name) === clean(art.name)) ?? null;
}

// What people read for a slot: its title, with the letter of an option before it.
export function slotName(key, slot) {
  const name = key.split('/')[1];
  if (!slot?.title) return name;
  return (name.startsWith('option-') ? name.slice(7).toUpperCase() + ' · ' : '') + slot.title;
}

// The id people read: VA02 when it comes from an option (T194), else vNNN.
export const versionName = version => version.code ?? version.id;

export function racesOf(catalog, arts) {
  const races = new Map((catalog?.races ?? []).map(({ id, name }) => [id, name]));
  for (const { race } of arts) if (!races.has(race)) races.set(race, race);
  return [...races].map(([id, name]) => ({ id, name }));
}

// Every unit or building of a race. `art` is its entry in our art, or null.
export function entriesOf(catalog, arts, race, kind) {
  const records = catalog?.races?.find(entry => entry.id === race)?.[kind] ?? [];
  const ours = arts.filter(entry => entry.race === race && kindOf(entry) === kind);
  const matches = Map.groupBy(ours, entry => catalogUnit(catalog, entry));
  return [
    ...records.flatMap(record => {
      const own = matches.get(record) ?? [null];
      // A building has one art for each style (T369).
      return own.map(art => ({ ...record, id: art?.unit ?? record.id, art,
        name: own.length > 1 ? record.name + ' · ' + (art.styleName ?? art.unit) : record.name }));
    }),
    ...ours.filter(entry => !catalogUnit(catalog, entry)).map(entry => ({ id: entry.unit, name: entry.name, art: entry })),
  ];
}

const isInGame = file => /^in-game\b/.test(file.name);
const wanted = {
  model: (stage, file) => file.kind === 'model',
  concept: (stage, file) => stage === 'concept' && file.kind === 'image' && !isInGame(file),
  views: (stage, file) => stage === 'views' && file.kind === 'image',
  'in-game': (stage, file) => isInGame(file) && ['image', 'video'].includes(file.kind),
  animation: (stage, file) => stage === 'animation' && file.kind === 'video',
};

// The whole unit comes first, then the body, then the parts.
function rank(key, show) {
  if (show === 'in-game' ? key === 'model/assembled' : ['model/assembled', 'model/light', 'concept/character'].includes(key)) return 0;
  if (key === 'concept/character') return 1;
  if (key.startsWith('concept/option-')) return 2;
  return key.endsWith('/body') ? 3 : 4;
}

const failed = version => version.verdict?.result === 'hard_fail';

function wbc2Choices(entry) {
  const levels = grownLevels(entry).filter(level => level.icon);
  if (levels.length) {
    return levels.map(level => ({ ref: 'level-' + level.level, label: 'Level ' + level.level, type: 'image', group: '', url: '/reference-assets/' + level.icon }));
  }
  const pictures = entry.portrait || entry.sheet
    ? [['portrait', 'Portrait', entry.portrait], ['sheet', 'Sheet with the game sprites', entry.sheet]] : [['icon', 'Portrait', entry.icon]];
  return pictures.filter(([, , path]) => path)
    .map(([ref, label, path]) => ({ ref, label, type: 'image', group: '', url: '/reference-assets/' + path }));
}

// { choices, lead }: every file of a unit that fits `show`, and the one to open
// on. `art` is the unit manifest. As on the cards, the newest version that did
// not fail its own check leads, except that an approved concept comes first.
export function choicesFor(entry, art, show) {
  if (show === 'wbc2') {
    const choices = wbc2Choices(entry);
    return { choices, lead: choices[0] ?? null };
  }
  const slots = Object.entries(art?.slots ?? {}).map(([key, slot]) => {
    const [stage] = key.split('/');
    const group = slotName(key, slot);
    const versions = slot.versions.map(version => ({ version, files: version.files.filter(file => wanted[show](stage, file)) }))
      .filter(({ files }) => files.length).reverse();
    const lead = (show === 'concept' && versions.find(({ version }) => version.id === slot.approved))
      || versions.find(({ version }) => !failed(version)) || versions[0];
    const choices = versions.flatMap(({ version, files }) => files.map(file => ({
      ref: [key, version.id, file.name].join('/'), key, version, file, group, type: file.kind,
      label: [versionName(version), version.id === slot.approved ? 'Approved' : failed(version) ? 'Failed its own check' : '',
        files.length > 1 ? file.name.replace(/\.[^.]+$/, '') : ''].filter(Boolean).join(' · '),
    })));
    return { key, choices, lead: choices.find(choice => choice.version === lead?.version) };
  }).filter(slot => slot.lead);
  slots.sort((a, b) => rank(a.key, show) - rank(b.key, show)
    || b.lead.version.created.localeCompare(a.lead.version.created) || a.key.localeCompare(b.key));
  return { choices: slots.flatMap(slot => slot.choices), lead: slots[0]?.lead ?? null };
}

// The address of a comparison: race/kind/id/show, then the picked file. Without
// a picked file the item always shows the current lead.
export function comparisonUrl(picks) {
  const items = picks.map(({ race, kind, id, show, ref }) => 'item='
    + [race, kind, id, show, ...(ref ? ref.split('/') : [])].map(encodeURIComponent).join('/'));
  return '/production/art/compare' + (items.length ? '?' + items.join('&') : '');
}

export function picksFrom(search) {
  return new URLSearchParams(search).getAll('item').map(item => {
    const [race, kind, id, show, ...ref] = item.split('/');
    return { race, kind, id, show, ref: ref.join('/') || null };
  }).filter(({ race, kind, id, show }) => race && id && kinds.some(([value]) => value === kind) && shows.some(([value]) => value === show))
    .slice(0, maxItems);
}

export function nextPick(picks) {
  const last = picks.at(-1);
  return { ...last, show: last.show === 'wbc2' ? 'model' : last.show, ref: null };
}
