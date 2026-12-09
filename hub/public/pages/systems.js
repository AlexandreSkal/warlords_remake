import { cards, el, main } from '../dom.js';

export const systems = [
  { id: 'combat', name: 'Combat' },
  { id: 'economy', name: 'Economy' },
  { id: 'progression', name: 'Progression' },
];

export default function render() {
  document.title = 'Systems · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, 'Systems'), cards(systems, ({ id }) => '/systems/' + id));
}
