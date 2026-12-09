import { api } from '../api.js';
import { link } from '../dom.js';
import { fields, heroDetail, missingContent, panel, recordLinks } from './heroes.js';

export default async function render({ class: id }) {
  const [content, magic] = await Promise.all([api('/api/content'), api('/api/hero-magic/schools')]);
  return heroDetail('classes', id, 'Hero class', (record, data) => {
    const races = record.races ?? content.races.filter(race => race.heroClasses?.includes(id)).map(race => race.id);
    const abilities = [...(record.abilities ?? [])].sort((a, b) => (a.level ?? 0) - (b.level ?? 0));
    const missing = () => missingContent(record.path, 'hero-classes');
    return [
      ...fields(record, { description: 'Description', statCaps: 'Stat caps', growth: 'Growth per level' }),
      record.profession && panel('Profession', recordLinks([record.profession], data.professions, '/heroes/professions/')),
      panel('Abilities by level', abilities.length ? recordLinks(abilities, data.abilities, '/heroes/abilities/')
        : missing()),
      panel('Allowed races', races.length ? recordLinks(races, content.races, '/races/') : missing()),
      panel('Allowed schools', record.schools?.length ? recordLinks(record.schools, magic.schools, '/magic/')
        : missing()),
      panel('Hero vs army', link('Planned in T023', '/production/tasks/T023')),
    ];
  });
}
