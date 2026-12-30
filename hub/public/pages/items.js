import { el, main } from '../dom.js';
import { itemOrigins, itemPicture, itemsBySlot } from '../hero-items.js';
import { heroCatalog, missingContent, pageTitle, panel } from './heroes.js';

const card = item => el('a', { class: 'card item-card', href: '/heroes/items/' + item.id },
  el('img', { src: itemPicture(item.id), alt: '', loading: 'lazy' }),
  el('strong', {}, item.name), el('span', {}, item.set ? item.set + ' set' : itemOrigins[item.origin] ?? ''));

export default async function render() {
  const { items } = await heroCatalog();
  pageTitle('Hero items');
  if (!items.length) return main.append(panel('Items', missingContent('heroes/items/<item>/item.json', 'items')));
  main.append(el('p', {}, items.length + ' items, pictures only. Values and set powers come with the balance.'),
    ...itemsBySlot(items).map(({ id, name, model, items: group }) => panel(name + ' (' + group.length + ')', [
      el('p', { class: 'empty' }, model ? 'Changes the look of the hero: gets a 3D model.' : 'Picture for the inventory only.'),
      el('div', { class: 'cards item-cards' }, group.map(card)),
    ], id ?? 'other')));
}
