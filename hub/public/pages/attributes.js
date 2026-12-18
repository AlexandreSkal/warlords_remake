// Attributes: hero skills and stats, unit stats, armor and damage types, each
// with what it affects and the mechanics that use it.
import { emptyPage } from '../components/empty-page.js';
import { heading } from '../components/page.js';
import { el, link, main } from '../dom.js';
import { editableKinds } from '../editable.js';
import { loadBalance } from '../balance-data.js';

export const kindNames = {
  'hero-skill': 'Hero skills', 'hero-stat': 'Hero stats', 'unit-stat': 'Unit stats',
  'armor-type': 'Armor types', 'damage-type': 'Damage types',
};

export default async function render() {
  const { attributesById } = await loadBalance();
  if (!attributesById.size) {
    return emptyPage({ title: 'Attributes', subject: 'attributes', path: 'content/attributes/',
      task: 'T100', reference: 'hero-skills' });
  }
  heading('Attributes', 'content/attributes/');
  const attributes = [...attributesById.values()];
  main.append(el('section', { class: 'panel', 'aria-label': 'Attribute files' },
    editableKinds.attribute.fields.kind.values.map(kind => {
      const items = attributes.filter(attribute => attribute.kind === kind);
      if (!items.length) return null;
      return el('section', { class: 'catalog-group', 'aria-label': kindNames[kind] }, el('h2', {}, kindNames[kind]),
        el('ul', { class: 'catalog-list' }, items.map(attribute => el('li', {},
          link(attribute.name, '/attributes/' + attribute.id),
          attribute.formula ? el('span', { class: 'muted' }, ' · ' + attribute.formula) : null,
          el('p', { class: 'muted' }, attribute.summary)))));
    })));
}
