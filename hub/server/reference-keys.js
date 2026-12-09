function nameKey(value) {
  if (typeof value !== 'string') return '';
  return value.normalize('NFKD').replace(/\p{Mark}/gu, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function numericId(value) {
  return Number.isSafeInteger(value) && value >= 0;
}

function codeKey(row) {
  return typeof row.code === 'string' && /^[a-z0-9-]+$/i.test(row.code) ? row.code : null;
}

const keyFor = {
  units: codeKey,
  buildings: codeKey,
  spells: row => {
    const school = nameKey(row.school);
    return school && numericId(row.id) ? `${school}/${row.id}` : null;
  },
  'hero-classes': row => nameKey(row.name),
  'hero-races': row => nameKey(row.race),
  'hero-abilities': row => {
    const owner = nameKey(row.owner);
    const name = nameKey(row.name);
    return owner && name ? `${owner}/${name}` : null;
  },
  'hero-skills': row => nameKey(row.skill),
  items: row => numericId(row.id) ? `item-${row.id}` : null,
};

export function referenceKey(dataset, row) {
  if (!row || !Object.hasOwn(keyFor, dataset)) return null;
  const key = keyFor[dataset](row);
  return key && !/^\d+$/.test(key) ? key : null;
}
