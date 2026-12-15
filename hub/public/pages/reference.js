import { renderReference } from '../components/reference-page.js';
import { asyncPanel } from '../components/panel.js';
import { api } from '../api.js';
import { button, el, main } from '../dom.js';

async function orphanedPairings() {
  const { pairs, missingDatasets } = await api('/api/comparisons?orphaned');
  const status = el('p', { role: 'status' });
  const empty = el('p', { tabindex: '-1' }, 'No orphaned pairings.');
  const list = el('ul');
  list.hidden = !pairs.length;
  empty.hidden = Boolean(pairs.length);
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
      const next = item.nextElementSibling?.querySelector('button')
        ?? item.previousElementSibling?.querySelector('button');
      item.remove();
      if (!list.childElementCount) {
        list.hidden = true;
        empty.hidden = false;
      }
      (next ?? empty).focus();
      status.textContent = 'Removed pairing ' + detail + '.';
    }, { 'aria-label': 'Remove pairing ' + detail });
    const item = el('li', {},
      el('span', { style: 'overflow-wrap: anywhere' }, detail), ' ', remove);
    list.append(item);
  }
  return el('div', {},
    ...missingDatasets.map(dataset => el('p', {}, `Could not check ${dataset}: reference data is missing.`)),
    list, empty, status);
}

export default async function reference(params) {
  await renderReference(params);
  if (params.dataset) return;
  main.append(asyncPanel('Orphaned pairings', null, orphanedPairings,
    'Could not load orphaned pairings.', { headingId: 'orphaned-pairings' }));
}
