import { button, el } from '../dom.js';
import { api } from '../api.js';

const dialog = document.querySelector('#feedback');
const form = document.querySelector('#comment-form');
const notice = document.querySelector('#notice');

let activeTarget;
let comments = [];
let noticeTimeout;
const commentControls = new Map();

const target = (path, field = null) => ({ path, field });

function announce(message) {
  clearTimeout(noticeTimeout);
  notice.textContent = message;
  notice.hidden = false;
  noticeTimeout = setTimeout(() => { notice.hidden = true; }, 6000);
}

async function refreshFeedback() {
  comments = await api('/api/feedback');
  document.querySelector('#pending').textContent = comments.filter(item => item.status === 'pending').length + ' pending';
  for (const [control, history] of commentControls) {
    if (control.isConnected) control.textContent = 'Comment (' + history().length + ')';
    else commentControls.delete(control);
  }
}

function commentButton(path, field, label, alternateTarget) {
  const matches = candidate => candidate && (
    (candidate.path === path && candidate.field === field) ||
    (candidate.path === alternateTarget?.path && candidate.field === alternateTarget.field)
  );
  const history = () => comments.filter(item => matches(item.target) || matches(item.target.legacy));
  const control = button('Comment (' + history().length + ')', () => {
    activeTarget = target(path, field);
    form.reset();
    document.querySelector('#comment-error').textContent = '';
    document.querySelector('#comment-target').textContent = label;
    document.querySelector('#comment-history').replaceChildren(...history().map(item => {
      const { path, field, legacy, unresolved } = item.target;
      const moved = legacy && (legacy.path !== path || legacy.field !== field);
      return el('article', {}, el('small', {}, item.status + ' · ' + new Date(item.createdAt).toLocaleString()),
        moved ? el('p', {}, 'moved from ' + legacy.path) : null,
        unresolved ? el('p', {}, 'Comment target unresolved.') : null,
        el('p', {}, item.text), item.suggestion ? el('p', {}, 'Suggested change: ' + item.suggestion) : null);
    }));
    dialog.showModal();
  }, { class: 'quiet', 'aria-label': 'Comment on ' + label });
  commentControls.set(control, history);
  return control;
}

document.querySelector('#cancel').addEventListener('click', () => dialog.close());
form.addEventListener('submit', async event => {
  event.preventDefault();
  const submit = form.querySelector('[type="submit"]');
  submit.disabled = true;
  try {
    await api('/api/feedback', { target: activeTarget, text: form.elements.text.value, suggestion: form.elements.suggestion.value });
    dialog.close();
    announce('Comment saved.');
    await refreshFeedback();
  } catch (error) {
    if (dialog.open) document.querySelector('#comment-error').textContent = error.message;
    else announce(error.message);
  } finally {
    submit.disabled = false;
  }
});

document.querySelector('#update').addEventListener('click', async event => {
  const control = event.currentTarget;
  control.disabled = true;
  try {
    const request = await api('/api/update', {});
    const count = request.pendingIds.length;
    announce('Update request saved with ' + count + (count === 1 ? ' pending comment.' : ' pending comments.'));
    await refreshFeedback();
  } catch (error) {
    announce(error.message);
  } finally {
    control.disabled = false;
  }
});

export { announce, commentButton, refreshFeedback };
