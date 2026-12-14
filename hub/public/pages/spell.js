import { emptyPage } from '../components/empty-page.js';
import { entityColumns } from '../components/entity.js';
import { display, el, link, main, valueText } from '../dom.js';
import { fields, missingContent, pageTitle, panel } from './heroes.js';
import { referencePanel } from '../components/reference-panel.js';
import { changesPanel } from '../components/changes.js';
import { schoolCatalog } from './school.js';

export default async function render({ school, spell: id }) {
  const { spells } = await schoolCatalog(school);
  const spell = spells.find(record => record.id === id);
  if (!spell) return emptyPage({ title: 'Spell', subject: 'spell data',
    path: 'content/magic/' + school + '/spells/' + id + '/spell.json', task: 'T020', reference: 'spells' });
  const effects = Object.entries(spell.effectPerMastery ?? {});
  pageTitle(spell.name, spell.draft);
  main.append(entityColumns([
    ...fields(spell, { description: 'Description', cost: 'Cost', target: 'Target' }),
    panel('Effect per mastery', effects.length
      ? el('div', { class: 'table-wrap' }, el('table', {},
        el('thead', {}, el('tr', {}, ['Mastery', 'Power', 'Scaling'].map(label => el('th', { scope: 'col' }, label)))),
        el('tbody', {}, effects.map(([level, effect]) => el('tr', {},
          el('th', { scope: 'row' }, level), el('td', {}, valueText(effect?.power)),
          el('td', {}, valueText(effect?.scaling)))))))
      : missingContent(spell.path, 'spells')),
    panel('VFX', spell.vfx == null ? missingContent(spell.path, 'spells') : display(spell.vfx)),
  ], [
    referencePanel(spell, 'spells'),
    panel('Design notes', link('Magic', '/guide/magic')),
    changesPanel(spell),
  ]));
}
