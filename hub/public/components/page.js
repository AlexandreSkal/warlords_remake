import { el, link, main } from '../dom.js';
import { commentButton } from './comments.js';

export function heading(title, path, draft = false, field = null, alternateTarget) {
  document.title = title + ' · Warlords Hub';
  main.append(el('div', { class: 'page-heading' }, el('h1', {}, title),
    path ? commentButton(path, field, title, alternateTarget) : null));
  if (draft) main.append(el('p', { class: 'draft' }, 'Draft'));
}

export function missing(section = 'Warlords Hub', href = '/') {
  document.title = 'Page not found · Warlords Hub';
  main.append(el('h1', {}, 'Page not found'));
  main.append(link('Back to ' + section, href));
}
