import { cards, el, main } from '../dom.js';

export const mechanics = [
  { id: 'combat', name: 'Combat' },
  { id: 'economy', name: 'Economy' },
  { id: 'progression', name: 'Progression' },
];

export default function render() {
  document.title = 'Mechanics · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, 'Mechanics'), cards(mechanics, ({ id }) => '/mechanics/' + id));
}
