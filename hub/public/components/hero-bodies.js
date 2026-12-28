// The bodies of a hero (T598): a dropdown that goes to the art of another one, and the
// portraits the player can choose with the body on the page. Null for any other unit.
import { el } from '../dom.js';
import { api } from '../api.js';
import { artUrl } from '../art-data.js';

export async function heroBodyPanel(race, unit) {
  const { body, bodies } = await api('/api/hero-bodies/' + race + '/' + unit);
  const now = bodies.find(entry => entry.id === body);
  if (!now) return null;
  const summary = el('p', { class: 'muted', id: 'hero-body-summary' }, now.summary);
  const select = el('select', { id: 'hero-body', 'aria-describedby': summary.id }, bodies.map(entry =>
    el('option', { value: entry.id, ...(entry.made ? {} : { disabled: '' }) }, entry.name + (entry.made ? '' : ' (not made yet)'))));
  select.value = body;
  select.addEventListener('change', () => location.assign(artUrl(race, bodies.find(entry => entry.id === select.value).art)));
  return el('div', {},
    el('div', { class: 'style-picker' }, el('label', { for: select.id }, 'Hero body'), select, summary),
    now.portraits.length ? el('ul', { class: 'hero-portraits', 'aria-label': 'Portraits' }, now.portraits.map(({ name, url }) =>
      el('li', {}, el('a', { href: url }, el('img', { src: url, alt: '', loading: 'lazy' }), name)))) : null);
}
