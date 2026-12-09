import { el, link, main } from '../dom.js';

export function emptyPage({ title, subject, path, task, reference }) {
  document.title = title + ' · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, title),
    el('section', { class: 'panel', 'aria-label': 'Empty state' },
      el('h2', {}, 'No ' + subject + ' yet.'),
      el('p', {}, 'Content source ', el('code', {}, path), '.'),
      el('p', {}, 'Planned in ', link(task, '/tasks/' + task), '.'),
      reference && el('p', {}, link('WBC2 reference', '/reference/' + reference))));
}
