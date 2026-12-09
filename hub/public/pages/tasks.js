import { api } from '../api.js';
import { announce, refreshFeedback } from '../components/comments.js';
import { restoreClosedTasks } from '../components/task-board.js';
import { button, el, main } from '../dom.js';

const outcomes = {
  succeeded: 'Last Update succeeded.',
  failed: 'Last Update failed.',
  timeout: 'Last Update timed out.',
};

function updatePanel() {
  const header = document.querySelector('#update');
  const status = el('p', { role: 'status' }, 'Checking Update status…');
  const log = el('p', { hidden: '' });
  const control = button('Update', submit, { disabled: '' });
  header.disabled = true;
  let timer;
  let requestId = 0;
  let submitting = false;

  function disable(value) {
    control.disabled = header.disabled = value;
  }

  async function readStatus() {
    clearTimeout(timer);
    const id = ++requestId;
    let interval = 5000;
    try {
      const { state, retryAfter, lastResult, deferredCount, logFile } = await api('/api/update/status');
      if (id !== requestId) return;
      const remaining = Math.max(0, Date.parse(retryAfter) - Date.now()) || 0;
      const running = state === 'running';
      const messages = [running ? 'Update running.' : remaining
        ? 'Update cooling down until ' + new Date(retryAfter).toLocaleTimeString() + '.' : 'Update idle.',
      outcomes[lastResult]];
      if (deferredCount) messages.push('Last Update deferred ' + deferredCount + (deferredCount === 1
        ? ' pending comment.' : ' pending comments.'));
      const description = messages.filter(Boolean).join(' ');
      if (status.textContent !== description) status.textContent = description;
      log.hidden = !logFile;
      if (logFile) log.replaceChildren('Log file ', el('code', {}, logFile));
      disable(submitting || running || remaining > 0);
      if (running) interval = 1000;
      else if (remaining) interval = Math.min(remaining, interval);
    } catch {
      if (id !== requestId) return;
      status.textContent = 'Could not load Update status.';
      disable(submitting);
    } finally {
      if (id === requestId) {
        const poll = () => {
          if (document.hidden) timer = setTimeout(poll, interval);
          else void readStatus();
        };
        timer = setTimeout(poll, interval);
      }
    }
  }

  async function submit() {
    if (submitting) return;
    submitting = true;
    disable(true);
    try {
      const response = await fetch('/api/update', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}',
      });
      const result = await response.json();
      if (response.status === 429) {
        const seconds = Number(response.headers.get('Retry-After'));
        announce(seconds > 0 ? 'Update cooling down. Try again in ' + seconds + ' seconds.' : result.error);
      } else if (response.ok) {
        const count = result.pendingIds.length;
        announce('Update request saved with ' + count + (count === 1 ? ' pending comment.' : ' pending comments.'));
      } else {
        announce(result.error);
      }
    } catch {
      announce('Could not request an Update.');
    } finally {
      submitting = false;
      await Promise.allSettled([readStatus(), refreshFeedback()]);
    }
  }

  header.addEventListener('click', event => {
    event.stopImmediatePropagation();
    void submit();
  }, { capture: true });
  void readStatus();
  return el('section', { 'aria-label': 'Update status', class: 'panel' },
    el('h2', {}, 'Update status'), status, log, control);
}

export default function renderTasks({ task }) {
  restoreClosedTasks();
  if (!task) main.querySelector('h1')?.after(updatePanel());
}
