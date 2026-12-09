import { catalogList, effectFields, fields, heroDetail } from './heroes.js';

export default function render({ profession }) {
  return heroDetail('professions', profession, 'Profession', (record, data) => [
    ...fields(record, effectFields),
    catalogList('Classes', 'classes', data.classes.filter(item => item.profession === record.id),
      '/heroes/classes/', 'heroes/classes/<class>/class.json', 'hero-classes'),
  ]);
}
