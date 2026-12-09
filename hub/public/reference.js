export function referenceGroup(key, row) {
  if (key === 'manual') return row.race;
  if (row.code?.startsWith('AC') && row.code !== 'ACSO') return 'Neutral (animal)';
  if (row.code?.startsWith('AS') && (row.races?.length ?? 0) !== 1) {
    return 'Shared (siege/naval)' + (row.races?.length ? ': ' + row.races.join(', ') : '');
  }
  return row.races?.join(', ') || row.race || Object.keys(row.manual_by_race ?? {}).join(', ') || 'Unassigned';
}

export const manualLabel = data => Number.isInteger(data.total)
  ? `Unmatched manual rows (${data.rows.length} of ${data.total})` : 'Unmatched manual rows';

export function rowName(row, index, key) {
  const namedKey = key === 'hero-races' ? row.race : key === 'hero-skills' ? row.skill : undefined;
  const name = String(row.name ?? row.Name ?? row.title ?? namedKey ?? row.code ?? row.id ?? 'Record ' + (index + 1));
  const qualifier = {
    buildings: row.show_level ? 'level ' + row.level : null,
    spells: row.school,
    'hero-abilities': row.owner,
    units: row.code,
  }[key];
  return qualifier ? name + ' (' + qualifier + ')' : name;
}

