import { api } from '../api.js';
import { el, empty, link, list } from '../dom.js';
import { asyncPanel } from './panel.js';

// Tasks with "map" in their area that are not closed (T715).
export function openTasks() {
  return asyncPanel('Open map tasks', null, async () => {
    const open = (await api('/api/tasks')).filter(task => task.area?.includes('map') && task.category !== 'Closed');
    return open.length ? list(open.map(task => [link(task.id + ' · ' + task.title, '/production/tasks/' + task.id),
      ' (' + task.status + ')', task.owner_action ? ' — ' + task.owner_action : null])) : empty('Nothing is open.');
  }, 'Could not load the tasks.');
}
