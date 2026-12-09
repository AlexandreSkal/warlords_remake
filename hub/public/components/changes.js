import { api } from '../api.js';
import { el, empty, list } from '../dom.js';
import { asyncPanel } from './panel.js';

export function changesPanel(record) {
  return asyncPanel('Changes', null, async () => {
    const params = new URLSearchParams({ path: record.path });
    const changes = await api('/api/changes?' + params);
    return changes.length ? list(changes.map(({ date, message }) => [
      el('time', { datetime: date }, new Date(date).toLocaleDateString()), ' · ' + message,
    ])) : empty('No recorded changes.');
  }, 'Could not load changes.');
}
