import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { editablePath } from '../editable.js';

function diffView(diff) {
  return el('pre', { class: 'diff' }, diff.split('\n').map(line => el('span', {
    class: line.startsWith('+') && !line.startsWith('+++') ? 'diff-added'
      : line.startsWith('-') && !line.startsWith('---') ? 'diff-removed' : 'diff-context',
  }, line + '\n')));
}

export default async function render() {
  document.title = 'Pending changes · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, 'Pending changes'),
    el('p', {}, 'Files under ', el('code', {}, 'content/'), ' changed since the last commit. ',
      'Edits saved in the Hub stay uncommitted until an agent reviews and commits them. Comments are in the ',
      link('Feedback inbox', '/production/feedback'), '.'));
  const { available, files, omitted, message } = await api('/api/pending-changes');
  if (!available) return main.append(empty(message));
  if (!files.length) return main.append(empty('No pending changes.'));
  main.append(el('ul', { class: 'pending-changes', 'aria-label': 'Changed files' }, files.map(file => {
    const target = editablePath(file.path);
    return el('li', {}, el('details', {},
      el('summary', {}, el('code', {}, file.path), ' · ' + file.status),
      target && file.status !== 'deleted'
        ? el('p', {}, link('Edit', '/edit/' + file.path.replace(/\/[^/]+\.json$/, '') + '/' + target.id)) : null,
      file.diff ? diffView(file.diff) : empty('No text diff.'),
      file.truncated ? el('p', { class: 'empty' }, 'Diff truncated.') : null));
  })), omitted ? el('p', { class: 'empty' }, omitted + ' more files not shown.') : null);
}
