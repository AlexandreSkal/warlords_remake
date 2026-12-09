export function initTasks() {
  const closed = document.querySelector('#closed-tasks');
  if (closed) {
    const storageKey = 'warlords.tasks.closed.open';
    try {
      closed.open = localStorage.getItem(storageKey) === 'true';
    } catch {
      // The group still works when storage is unavailable.
    }
    // Persist before navigation can discard the queued details toggle event.
    new MutationObserver(() => {
      try {
        localStorage.setItem(storageKey, String(closed.open));
      } catch {
        // The current page keeps the user's selection.
      }
    }).observe(closed, { attributeFilter: ['open'] });
  }
}
import { emptyPage } from '../components/empty-page.js';


export default function renderTasks() {
  emptyPage({
    title: 'Tasks',
    subject: 'production task data',
    path: 'tasks/',
    task: 'T025',
  });
}
