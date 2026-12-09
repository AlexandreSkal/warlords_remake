import { button, el } from '../dom.js';
import { commentButton } from './comments.js';

export function section(label, path, field, content) {
  return el('section', { class: 'panel' },
    el('div', { class: 'section-heading' }, el('h2', {}, label), commentButton(path, field, label)), content);
}

export function asyncPanel(label, controls, load, errorMessage) {
  const block = el('section', { class: 'panel', 'aria-label': label },
    el('div', { class: 'section-heading' }, el('h2', {}, label), controls));
  const body = el('div');
  block.append(body);
  async function refresh() {
    const status = message => el('p', { role: 'status' }, message);
    body.replaceChildren(status('Loading…'));
    try {
      body.replaceChildren(await load());
    } catch {
      body.replaceChildren(status(errorMessage), button('Retry', refresh));
    }
  }
  void refresh();
  return block;
}
