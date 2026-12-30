import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadCatalog } from '../catalog.js';
import { editablePath, mechanicCatalog, validateEditable } from '../../public/editable.js';
import { campaignPath, validateCampaign } from './campaign.js';
import { validateContent } from './index.js';
import { mapPath, validateMechanicsMap } from './mechanics-map.js';

const layouts = [
  'ui/*.json',
  'systems/combat.json', 'systems/economy.json', 'systems/progression.json', 'systems/magic.json',
  'races/*/race.json', 'races/*/hero.json',
  'races/*/units/*/unit.json', 'races/*/buildings/*/building.json', 'buildings/shared/*/building.json',
  'heroes/professions/*.json', 'heroes/classes/*/class.json',
  'heroes/abilities/*.json', 'heroes/skills/*.json', 'heroes/items/*/item.json',
  'magic/*/school.json', 'magic/*/spells/*/spell.json',
  'world/world.json', 'world/etheria.json', 'world/etheria/borders.json', 'world/maps/*/map.json',
  'neutral/units/*/{id}.json', 'neutral/objects/*/{id}.json',
  'balance/units/*.json', 'mechanics/*.json', 'attributes/*.json', 'mechanics-map/*.json',
].map(layout => layout.split('/'));

function matches(segment, name, parent) {
  if (segment === '*') return /^[a-z0-9-]+$/.test(name);
  if (segment === '*.json') return /^[a-z0-9-]+\.json$/.test(name);
  if (segment === '{id}.json') return name === `${parent}.json`;
  return segment === name;
}

export function editableErrors(files) {
  const catalog = mechanicCatalog(Object.entries(files)
    .filter(([path]) => editablePath(path)?.kind === 'mechanic').map(([, data]) => data));
  return Object.entries(files).filter(([path]) => editablePath(path))
    .flatMap(([path, data]) => validateEditable(path, data, { catalog })
      .map(({ field, message }) => ({ path: field ? path + '#' + field : path, message })));
}

export async function validateContentDirectory(root) {
  const files = Object.create(null);
  const errors = [];
  const warnings = [];

  async function readDirectory(parts) {
    let entries;
    try {
      entries = await readdir(join(root, ...parts), { withFileTypes: true });
    } catch {
      errors.push({ path: parts.join('/') || '.', message: 'Cannot read content directory' });
      return;
    }
    entries.sort((a, b) => a.name.localeCompare(b.name));
    for (const entry of entries) {
      if (entry.isSymbolicLink()) {
        warnings.push({ path: [...parts, entry.name].join('/'), message: 'Symbolic link skipped' });
        continue;
      }
      if (!parts.length && ['knowledge', 'feedback', 'playtests'].includes(entry.name)) continue;
      const next = [...parts, entry.name];
      if (entry.isDirectory()) {
        await readDirectory(next);
      } else if (entry.isFile() && /\.json$/i.test(entry.name)) {
        const path = next.join('/');
        const recognised = layouts.some(layout => layout.length === next.length &&
          layout.every((segment, index) => matches(segment, next[index], next[index - 1])));
        if (!recognised) {
          const legacy = /^(?:races\/[^/]+\.json$|(?:units|worlds)\/)/.test(path);
          warnings.push({ path, message: legacy ? 'v1 layout, migrated by T017' : 'Unrecognised content file' });
          continue;
        }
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

  await readDirectory([]);
  const editable = editableErrors(files);
  const map = validateMechanicsMap(Object.fromEntries(Object.entries(files).filter(([path]) => mapPath.test(path))), root);
  const campaign = files[campaignPath] === undefined ? []
    : validateCampaign(files[campaignPath]).map(({ field, message }) => ({ path: campaignPath + (field && '#' + field), message }));
  const report = validateContent(files);
  const reference = process.env.HUB_REFERENCE_DIR || fileURLToPath(new URL('../../../reverse-engineering/extracted/', import.meta.url));
  const { warnings: training } = await loadCatalog(reference);
  warnings.push(...training);
  return { errors: [...errors, ...editable, ...map.errors, ...campaign, ...report.errors], warnings: [...warnings, ...map.warnings, ...report.warnings], validatedFiles: Object.keys(files).length };
}
