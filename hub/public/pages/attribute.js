// One attribute: what it is, what it affects and the mechanics that use it.
import { heading, missing } from '../components/page.js';
import { el, empty, link, list, main } from '../dom.js';
import { loadBalance } from '../balance-data.js';

const kindNames = {
  'hero-skill': 'Hero skill', 'hero-stat': 'Hero stat', 'unit-stat': 'Unit stat',
  'armor-type': 'Armor type', 'damage-type': 'Damage type',
};

export default async function render({ attribute: id }) {
  const { attributesById, mechanicsById } = await loadBalance();
  const attribute = attributesById.get(id);
  if (!attribute) return missing('Mechanics map', '/game/mechanics?in=attributes');
  main.append(link('Back to the Mechanics map', '/game/mechanics?at=attributes/' + id));
  heading(attribute.name, 'attributes/' + id + '.json');
  const mechanics = (attribute.mechanics ?? []).map(mechanicId => {
    const mechanic = mechanicsById.get(mechanicId);
    return mechanic ? el('span', {}, link(mechanic.name, '/mechanics/' + mechanicId), ' · ' + mechanic.status)
      : el('span', { class: 'field-error' }, mechanicId + ' (unknown mechanic)');
  });
  main.append(el('section', { class: 'panel', 'aria-label': 'Attribute' },
    el('p', {}, kindNames[attribute.kind] ?? attribute.kind, attribute.formula ? ' · Formula ' + attribute.formula : ''),
    el('p', {}, attribute.summary),
    el('h2', {}, 'Affects'), attribute.affects?.length ? list(attribute.affects) : empty('Nothing listed yet.'),
    el('h2', {}, 'Mechanics'), mechanics.length ? list(mechanics) : empty('No mechanic uses it yet.'),
    attribute.notes ? el('p', { class: 'muted' }, attribute.notes) : null,
    el('p', {}, link('Edit this attribute', '/edit/attributes/' + id))));
}
