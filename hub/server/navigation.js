import { readFile } from 'node:fs/promises';
import { join } from 'node:path';

export async function navigationRaces(reference, designs) {
  const names = new Map();
  try {
    const rows = JSON.parse(await readFile(join(reference, 'tech-tree.json'), 'utf8'));
    for (const { race } of rows) {
      names.set(race.toLowerCase().replaceAll(' ', '-'), race);
    }
  } catch (error) {
    if (error.code !== 'ENOENT') console.warn('Cannot load reference races');
  }
  if (!names.size) {
    // Keep known deep links recoverable before the first extraction.
    for (const race of ['Humans', 'Dwarves', 'Undead', 'Barbarians', 'Minotaurs', 'Orcs',
      'High Elves', 'Wood Elves', 'Dark Elves', 'Fey', 'Dark Dwarves', 'Daemons']) {
      names.set(race.toLowerCase().replaceAll(' ', '-'), race);
    }
  }
  // Catalog race for units every race shares (T092).
  names.set('common', 'Common');
  for (const { id, name } of designs) names.set(id, name);
  return Array.from(names, ([id, name]) => ({ id, name }));
}
