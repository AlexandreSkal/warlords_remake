const datasets = {
  units: ['Game unit records', 'units-merged.json'],
  manual: ['Unmatched manual rows', 'units.json'],
  buildings: ['Buildings', 'buildings.json'],
  spells: ['Spells', 'spells.json'],
  'hero-classes': ['Hero classes', 'hero-classes.json'],
  'hero-races': ['Hero races', 'hero-races.json'],
  'hero-abilities': ['Hero abilities', 'hero-abilities.json'],
  'hero-skills': ['Hero skills', 'hero-skills.json'],
  items: ['Items', 'items.json'],
  'tech-tree': ['Tech tree', 'tech-tree.json'],
  combat: ['Combat', 'combat.json'],
  campaign: ['Campaign provinces', 'campaign.json'],
};

const referencePath = key => 'reverse-engineering/extracted/' + datasets[key][1];

const referenceUrl = (key, index) => '/reference/' + key + (index === undefined ? '' : '/' + index);

const referenceIndex = (key, row, position) => key === 'manual' ? row.manual_index : position;
function fieldLabel(key, field) {
  if (key === 'manual' && field === 'race') return 'Manual group';
  return field.replaceAll('_', ' ').replace(/^./, letter => letter.toUpperCase());
}

const visibleReferenceField = (row, field) =>
  !['icon', 'manual_index', 'upgrade_chain', 'show_level'].includes(field)
    && (field !== 'file' || !Array.isArray(row.files));
const referenceValue = (field, value) => field === 'files' && Array.isArray(value) ? value.join(', ') : value;

export { datasets, referencePath, referenceUrl, referenceIndex, fieldLabel, visibleReferenceField, referenceValue };
