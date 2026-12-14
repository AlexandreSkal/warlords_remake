import { renderReference } from '../components/reference-page.js';
import { asyncPanel } from '../components/panel.js';
import { api } from '../api.js';
import { button, el, main } from '../dom.js';

async function orphanedPairings() {
  const pairs = await api('/api/comparisons?orphaned');
  const status = el('p', { role: 'status', tabindex: '-1' });
  const list = el('ul');
  const empty = () => {
    list.hidden = true;
    status.textContent = 'No orphaned pairings.';
  };
  for (const { path, pair } of pairs) {
    const detail = path + ' · ' + pair;
    const remove = button('Remove', async () => {
      remove.disabled = true;
      status.textContent = '';
      try {
        await api('/api/comparisons', { path, remove: pair });
      } catch (error) {
        status.textContent = 'Could not remove pairing. ' + error.message;
        remove.disabled = false;
        remove.focus();
        return;
      }
      item.remove();
      const next = list.querySelector('button');
      if (!next) empty();
      (next ?? status).focus();
    }, { 'aria-label': 'Remove pairing ' + detail });
    const item = el('li', {},
      el('span', { style: 'overflow-wrap: anywhere' }, detail), ' ', remove);
    list.append(item);
  }
  if (!pairs.length) empty();
  return el('div', {}, list, status);
}

export default async function referenceRecord(params) {
  await renderReference(params);
  main.append(asyncPanel('Orphaned pairings', null, orphanedPairings,
    'Could not load orphaned pairings.', { headingId: 'orphaned-pairings' }));
}
