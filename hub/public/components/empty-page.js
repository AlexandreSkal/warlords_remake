import { el, link, main } from '../dom.js';

import { heading } from './page.js';

export function emptyPage({ title, subject, path, task, reference }) {
  heading(title, 'content/');
  main.append(el('section', { class: 'panel', 'aria-label': 'Empty state' },
      el('h2', {}, 'No ' + subject + ' yet.'),
      el('p', {}, 'Content source ', el('code', {}, path), '.'),
      el('p', {}, 'Planned in ', link(task, '/production/tasks/' + task), '.'),
      reference && el('p', {}, link('WBC2 reference', '/reference/' + reference))));
}
