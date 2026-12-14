import { glob, lstat, readFile, realpath } from 'node:fs/promises';
import { join, sep } from 'node:path';
import { buildingUrl, raceUrl, referenceUrl, unitUrl } from '../public/urls.js';
import { rowName } from '../public/reference.js';
import { loadKnowledgeIndex, loadReference, loadTasks, referenceFiles } from './files.js';
import { referenceKey } from './reference-keys.js';

const catalogs = [
  ['Heroes', 'races/*/hero.json', ([, race]) => '/races/' + race + '/hero'],
  ['Heroes', 'heroes/professions/*.json', ([, kind, id]) => '/heroes/' + kind + '/' + id],
  ['Heroes', 'heroes/classes/*/class.json', ([, kind, id]) => '/heroes/' + kind + '/' + id],
  ['Heroes', 'heroes/abilities/*.json', ([, kind, id]) => '/heroes/' + kind + '/' + id],
  ['Heroes', 'heroes/skills/*.json', ([, kind, id]) => '/heroes/' + kind + '/' + id],
  ['Heroes', 'heroes/items/*/item.json', ([, kind, id]) => '/heroes/' + kind + '/' + id],
  ['Magic', 'magic/*/school.json', ([, school]) => '/magic/' + school],
  ['Magic', 'magic/*/spells/*/spell.json', ([, school, , spell]) => '/magic/' + school + '/spells/' + spell],
  ['Neutrals', 'neutral/{units,objects}/*/*.json', ([, kind, id, file]) => file === id ? '/world/neutral/' + kind + '/' + id : null],
];

async function searchRecords(directory, pattern) {
  if (!directory) return [];
  const records = [];
  for await (const path of glob(pattern, { cwd: directory })) {
    const parts = path.slice(0, -5).split(sep);
    if (parts.some(part => !/^[a-z0-9-]+$/.test(part))) continue;
    const file = join(directory, path);
    try {
      if (await realpath(file) !== file || !(await lstat(file)).isFile()) continue;
      const record = JSON.parse((await readFile(file, 'utf8')).replace(/^\uFEFF/, ''));
      if (record && typeof record === 'object' && !Array.isArray(record)) records.push({ parts, record });
    } catch (error) {
      if (error.code !== 'ENOENT' && !(error instanceof SyntaxError)) throw error;
    }
  }
  return records.sort((a, b) => a.parts.join('/').localeCompare(b.parts.join('/')));
}

async function searchContent(directory) {
  const collect = async (pattern, identify) => (await searchRecords(directory, pattern))
    .map(({ parts, record }) => ({ ...record, ...identify(parts) }));
  const [nestedRaces, world, maps, shared] = await Promise.all([
    collect('races/*/race.json', ([, id]) => ({ id })),
    searchRecords(directory, 'world/world.json').then(records =>
      records.map(({ record }) => ({ id: 'world', ...record }))),
    collect('world/maps/*/map.json', ([, , id]) => ({ id })),
    collect('buildings/shared/*/building.json', ([, , id]) => ({ id })),
  ]);
  const legacy = !nestedRaces.length && !world.length;
  const races = legacy ? await collect('races/*.json', ([, id]) => ({ id })) : nestedRaces;
  const worlds = legacy ? await collect('worlds/*.json', ([, id]) => ({ id })) : world;
  const [units, buildings] = await Promise.all([
    Promise.all(races.map(({ id: race }) => legacy
      ? collect('units/' + race + '/*.json', ([, , id]) => ({ id, race }))
      : collect('races/' + race + '/units/*/unit.json', ([, , , id]) => ({ id, race })))),
    Promise.all(races.map(({ id: race }) =>
      collect('races/' + race + '/buildings/*/building.json', ([, , , id]) => ({ id, race })))),
  ]);
  return { races, units: units.flat(), buildings: [...buildings.flat(), ...shared], worlds, maps };
}

async function catalogEntries(directory, races) {
  const files = await Promise.all(catalogs.map(async ([type, pattern, makeUrl]) => {
    const entries = [];
    for (const { parts, record: { name } } of await searchRecords(directory, pattern)) {
      if (parts[0] === 'races' && !races.has(parts[1])) continue;
      const url = makeUrl(parts);
      if (url && typeof name === 'string' && name.trim()) entries.push({ type, title: name, url });
    }
    return entries;
  }));
  const records = files.flat();
  const schools = new Set(records.filter(record => /^\/magic\/[^/]+$/.test(record.url)).map(record => record.url));
  return records.filter(record => !record.url.includes('/spells/') || schools.has(record.url.split('/spells/')[0]));
}

async function referenceEntries(root, dataset) {
  const { rows } = await loadReference(root, dataset).catch(error => {
    if (error instanceof SyntaxError) return { rows: [] };
    throw error;
  });
  const keys = rows.map(row => dataset === 'manual' ? row.manual_index : referenceKey(dataset, row));
  const counts = new Map();
  for (const key of keys) counts.set(key, (counts.get(key) ?? 0) + 1);
  return rows.flatMap((row, index) => {
    const key = keys[index];
    return key == null || counts.get(key) !== 1 ? [] : [
      { type: 'Reference', title: rowName(row, index, dataset), url: referenceUrl(dataset, key) },
    ];
  });
}

export async function loadSearchIndex({ content, knowledge, tasks, reference }) {
  const directory = await realpath(content).catch(error => {
    if (error.code === 'ENOENT') return null;
    throw error;
  });
  const [data, guide, taskRecords, references] = await Promise.all([
    searchContent(directory),
    loadKnowledgeIndex(knowledge),
    loadTasks(tasks),
    Promise.all(Object.keys(referenceFiles).map(dataset => referenceEntries(reference, dataset))),
  ]);
  const { races, units, buildings, worlds, maps } = data;
  const entries = [];
  const add = (type, records, url) => {
    for (const record of records) {
      entries.push({ type, title: record.name || record.id, url: url(record) });
    }
  };
  add('Races', races, raceUrl);
  add('Units', units, unitUrl);
  for (const race of races) {
    const catalog = new Map(buildings.filter(record => !record.race && race.sharedBuildings?.includes(record.id))
      .map(record => [record.id, { ...record, race: race.id }]));
    for (const record of buildings.filter(record => record.race === race.id)) catalog.set(record.id, record);
    add('Buildings', catalog.values(), buildingUrl);
  }
  add('Worlds', worlds, world => '/world/' + world.id);
  for (const world of worlds) {
    add('Regions', world.regions ?? [], region => '/world/' + world.id + '?region=' + encodeURIComponent(region.id));
  }
  add('Maps', maps, map => '/world/maps/' + map.id);
  return [
    ...entries,
    ...await catalogEntries(directory, new Set(races.map(race => race.id))),
    ...references.flat(),
    ...guide.map(page => ({ type: 'Guide', title: page.title, url: '/guide/' + page.id })),
    ...taskRecords.map(task => ({ type: 'Tasks', title: task.id + ' · ' + task.title, url: '/production/tasks/' + task.id })),
  ];
}
