import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { validateContent } from './index.js';

const layouts = [
  'systems/combat.json', 'systems/economy.json', 'systems/progression.json', 'systems/magic.json',
  'races/*/race.json', 'races/*/hero.json',
  'races/*/units/*/unit.json', 'races/*/buildings/*/building.json', 'buildings/shared/*/building.json',
  'heroes/professions/*.json', 'heroes/classes/*/class.json',
  'heroes/abilities/*.json', 'heroes/skills/*.json', 'heroes/items/*/item.json',
  'magic/*/school.json', 'magic/*/spells/*/spell.json',
  'world/world.json', 'world/maps/*/map.json', 'world/*/world.json', 'world/*/maps/*/map.json',
  'neutral/units/*/{id}.json', 'neutral/objects/*/{id}.json',
].map(layout => layout.split('/'));

function matches(segment, name, parent) {
  if (segment === '*') return /^[a-z0-9-]+$/.test(name);
  if (segment === '*.json') return /^[a-z0-9-]+\.json$/.test(name);
  if (segment === '{id}.json') return name === `${parent}.json`;
  return segment === name;
}

export async function validateContentDirectory(root) {
  const files = Object.create(null);
  const errors = [];

  async function readDirectory(parts, patterns) {
    let entries;
    try {
      entries = await readdir(join(root, ...parts), { withFileTypes: true });
    } catch {
      errors.push({ path: parts.join('/') || '.', message: 'Cannot read content directory' });
      return;
    }
    entries.sort((a, b) => a.name.localeCompare(b.name));
    for (const entry of entries) {
      const relevant = patterns.filter(([segment]) => matches(segment, entry.name, parts.at(-1)));
      if (!relevant.length || entry.isSymbolicLink()) continue;
      const next = [...parts, entry.name];
      if (entry.isDirectory()) {
        const nested = relevant.filter(pattern => pattern.length > 1).map(pattern => pattern.slice(1));
        if (nested.length) await readDirectory(next, nested);
      } else if (entry.isFile() && relevant.some(pattern => pattern.length === 1)) {
        const path = next.join('/');
        let contents;
        try {
          contents = await readFile(join(root, ...next), 'utf8');
        } catch {
          errors.push({ path, message: 'Cannot read content file' });
          continue;
        }
        try {
          files[path] = JSON.parse(contents.replace(/^\uFEFF/, ''));
        } catch {
          errors.push({ path, message: 'Invalid JSON' });
        }
      }
    }
  }

  await readDirectory([], layouts);
  const report = validateContent(files);
  return { errors: [...errors, ...report.errors], warnings: report.warnings };
}
