import { contentFileList } from '../components/content-files.js';
import { cards, el, main } from '../dom.js';

export const mechanics = [
  { id: 'combat', name: 'Combat' },
  { id: 'economy', name: 'Economy' },
  { id: 'progression', name: 'Progression' },
];

export default async function render() {
  document.title = 'Mechanics · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, 'Mechanics'), cards(mechanics, ({ id }) => '/mechanics/' + id));
  const files = await contentFileList('mechanics');
  if (files) main.append(el('section', { class: 'panel', 'aria-label': 'Mechanic catalog' }, el('h2', {}, 'Catalog'), files));
}
