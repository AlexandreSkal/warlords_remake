import { emptyPage } from '../components/empty-page.js';
import { api } from '../api.js';
import { main } from '../dom.js';
import { catalogList, fields, pageTitle } from './heroes.js';
import { referencePanel } from '../components/reference-panel.js';
import { changesPanel } from '../components/changes.js';

export const schoolCatalog = id => api('/api/hero-magic/schools/' + id);

export default async function render({ school: id }) {
  const { school, spells } = await schoolCatalog(id);
  const directory = 'magic/' + id;
  if (!school) return emptyPage({ title: 'School', subject: 'school data',
    path: 'content/' + directory + '/school.json', task: 'T020', reference: 'spells' });
  pageTitle(school.name, school.draft);
  main.append(...fields(school, { description: 'Description', masteryLevels: 'Mastery levels' }),
    catalogList('Spells', 'spells', spells, '/' + directory + '/spells/',
      directory + '/spells/<spell>/spell.json', 'spells'),
    referencePanel(school, 'spells'), changesPanel(school));
}
