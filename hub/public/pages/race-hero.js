import { emptyPage } from '../components/empty-page.js';
import { api } from '../api.js';
import { el, link, main } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { entityColumns, entitySection, recordFields } from '../components/entity.js';
import { modelPanel } from '../components/model-panel.js';
import { heading } from '../components/page.js';
import { heroCatalog, missingContent, panel, recordLinks } from './heroes.js';
import { referencePanel } from '../components/reference-panel.js';
import { changesPanel } from '../components/changes.js';

export default async function render({ race }) {
  const { raceHeroes } = await api('/api/content');
  const hero = raceHeroes.find(record => record.race === race);
  if (!hero) return emptyPage({ title: 'Race hero', subject: 'race hero data',
    path: 'content/races/' + race + '/hero.json', task: 'T020', reference: 'hero-races' });

  const { abilities } = await heroCatalog();
  heading(hero.name, hero.path, hero.draft);
  main.append(modelPanel(hero), entityColumns([
    ...recordFields(hero, { stats: 'Base stats' }),
    entitySection(hero, 'Race abilities', 'abilities', hero.abilities?.length
      ? recordLinks(hero.abilities, abilities, '/heroes/abilities/')
      : missingContent(hero.path, 'hero-races')),
  ], [
    el('section', { class: 'panel', 'aria-label': 'Comments' }, el('h2', {}, 'Comments'),
      commentButton(hero.path, null, hero.name + ' comments')),
    referencePanel(hero, 'hero-races'),
    panel('Design notes', link('Heroes and progression', '/guide/heroes-progression')),
    changesPanel(hero),
  ]));
}
