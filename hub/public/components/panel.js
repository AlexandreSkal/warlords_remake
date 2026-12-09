import { button, el } from '../dom.js';
import { commentButton } from './comments.js';

export function section(label, path, field, content) {
  return el('section', { class: 'panel' },
    el('div', { class: 'section-heading' }, el('h2', {}, label), commentButton(path, field, label)), content);
}

export function asyncPanel(label, controls, load, errorMessage, { lazy = false, startLabel, headingId } = {}) {
  const name = headingId ? { 'aria-labelledby': headingId } : { 'aria-label': label };
  const block = el('section', { class: 'panel', ...name },
    el('div', { class: 'section-heading' }, el('h2', headingId ? { id: headingId } : {}, label), controls));
  const body = el('div');
  block.append(body);
  async function refresh() {
    const status = message => el('p', { role: 'status' }, message);
    if (body.contains(document.activeElement)) {
      block.tabIndex = -1;
      block.focus();
    }
    body.replaceChildren(status('Loading…'));
    try {
      body.replaceChildren(await load());
    } catch {
      body.replaceChildren(status(errorMessage), button('Retry', refresh));
    }
  }
  if (startLabel) {
    body.append(button(startLabel, refresh));
  } else if (lazy) {
    body.append(el('p', { role: 'status' }, 'Loading…'));
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      observer.disconnect();
      void refresh();
    });
    observer.observe(block);
  } else {
    void refresh();
  }
  return block;
}
