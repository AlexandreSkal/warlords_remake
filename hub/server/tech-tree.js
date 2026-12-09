import { readFile, realpath } from 'node:fs/promises';
import { join, sep } from 'node:path';
import { loadContent } from './files.js';
import { deriveTier } from './schema/index.js';

export function buildTechTree({ races, buildings, units }, raceId) {
  const race = races.find(record => record.id === raceId);
  if (!race) return null;
  const catalog = new Map(buildings
    .filter(record => !record.race && race.sharedBuildings?.includes(record.id))
    .map(record => [record.id, record]));
  for (const building of buildings.filter(record => record.race === raceId)) {
    catalog.set(building.id, building);
  }
  const nodes = new Map();
  const add = (id, type, label, tier, gates, details = {}) => {
    if (!nodes.has(id)) nodes.set(id, { id, type, label, tier, gates, ...details });
  };
  const racePath = '/races/' + raceId;
  for (const [id, building] of catalog) {
    let previous;
    const levels = (Array.isArray(building.levels) ? building.levels : [])
      .filter(level => Number.isSafeInteger(level?.level) && level.level > 0)
      .sort((a, b) => a.level - b.level);
    for (const level of levels) {
      const key = id + '@' + level.level;
      const tier = deriveTier([], key, catalog);
      const gates = Array.isArray(level.requires) ? level.requires : [];
      add(key, 'building', building.name + ' · Level ' + level.level, tier,
        previous ? [previous, ...gates] : gates,
        { href: racePath + '/buildings/' + id + '?level=' + level.level, shared: !building.race });
      for (const entry of Array.isArray(level.research) ? level.research : []) {
        if (entry?.id) add('research:' + entry.id, 'research', entry.name || entry.id, tier, [key]);
      }
      previous = key;
    }
  }
  for (const unit of units.filter(record => record.race === raceId)) {
    const requirements = Array.isArray(unit.requires) ? unit.requires : [];
    add('unit:' + unit.id, 'unit', unit.name, deriveTier(requirements, unit.producedBy, catalog),
      unit.producedBy ? [unit.producedBy, ...requirements] : requirements, { href: racePath + '/units/' + unit.id });
  }
  for (const node of [...nodes.values()]) {
    for (const gate of node.gates) {
      const match = typeof gate === 'string' && /^hero@([1-9][0-9]*)$/.exec(gate);
      if (!match || !Number.isSafeInteger(Number(match[1]))) continue;
      add(gate, 'hero', 'Hero level ' + match[1], node.tier, []);
      const hero = nodes.get(gate);
      hero.tier = Math.min(hero.tier, node.tier);
    }
  }
  return {
    race: race.name,
    nodes: [...nodes.values()].map(({ gates, ...node }) => ({
      ...node,
      requires: [...new Set(gates)].filter(gate => nodes.has(gate)),
      unresolved: [...new Set(gates)].filter(gate => !nodes.has(gate)).map(String),
    })).sort((a, b) => a.tier - b.tier),
  };
}

export const buildingAsset = /^(?:races\/[a-z0-9-]+\/buildings|buildings\/shared)\/[a-z0-9-]+\/[a-z0-9][a-z0-9-]*\.glb$/;

export async function techTreeRoute(response, pathname, params, { content, reference, serve, json }) {
  if (pathname === '/api/tech-tree') {
    const tree = buildTechTree(await loadContent(content), params.get('race'));
    return json(response, tree ? 200 : 404, tree ?? { error: 'Unknown race' });
  }
  if (pathname === '/api/tech-tree/reference') {
    try {
      const rows = JSON.parse(await readFile(join(reference, 'tech-tree.json'), 'utf8'));
      if (!Array.isArray(rows)) throw new Error('Invalid reference tech tree');
      return json(response, 200, { rows });
    } catch (error) {
      if (error.code === 'ENOENT') return json(response, 200, { rows: [], missing: true });
      return json(response, 500, { error: 'Could not load the WBC2 tech tree' });
    }
  }
  const path = pathname.slice('/model-assets/'.length);
  try {
    const root = await realpath(content);
    const file = await realpath(join(root, path));
    if (file === root + sep + path.split('/').join(sep)) {
      return await serve(response, file, 'model/gltf-binary');
    }
  } catch (error) {
    if (!['ENOENT', 'ENOTDIR'].includes(error.code)) throw error;
  }
  return json(response, 404, { error: 'Model asset not found' });
}
