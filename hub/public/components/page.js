import { el, link, main } from '../dom.js';
import { commentButton } from './comments.js';

export function heading(title, path, draft = false, field = null, legacyPath) {
  document.title = title + ' · Warlords Hub';
  main.append(el('div', { class: 'page-heading' }, el('h1', {}, title), commentButton(path, field, title, legacyPath)));
  if (draft) main.append(el('p', { class: 'draft' }, 'Draft'));
}

export function missing(section = 'Warlords Hub', href = '/') {
  heading('Page not found', 'content/');
  main.append(link('Back to ' + section, href));
}
