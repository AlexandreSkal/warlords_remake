import { api } from '../api.js';
import { el, link, list, main } from '../dom.js';
import { asyncPanel } from '../components/panel.js';
import { changesPanel } from '../components/changes.js';
import { heading, missing } from '../components/page.js';

const logUrl = '/design/decisions';

export function decisionBody(record) {
  const article = el('article', { class: 'markdown' });
  // Only the server's allow-listed Markdown renderer supplies this HTML.
  article.innerHTML = record.html;
  return article;
}

function status(record) {
  return record.status === 'decided' ? 'Decided' : 'Open';
}

function dated(record) {
  return record.date ? [' · ', el('time', { datetime: record.date }, record.date)] : [];
}

function missingRecords() {
  return el('p', {}, 'Add a Markdown record with title and status in ',
    el('code', {}, 'content/design/decisions/'), '. See ', link('T026', '/production/tasks/T026'), '.');
}

export default async function render({ decision }) {
  if (!decision) {
    heading('Decisions');
    main.append(asyncPanel('Decision log', null, async () => {
      const records = await api('/api/decisions');
      return records.length ? list(records.map(record => [
        link(record.title, logUrl + '/' + encodeURIComponent(record.id)), ' · ' + status(record), ...dated(record),
      ])) : missingRecords();
    }, 'Could not load decisions.'));
    return;
  }
  const response = await fetch('/api/decisions/' + encodeURIComponent(decision));
  if (response.status === 404) return missing('Decisions', logUrl);
  if (!response.ok) throw new Error('Could not load decision.');
  const record = await response.json();
  heading(record.title);
  main.append(el('section', { class: 'panel', 'aria-label': 'Record' },
      el('h2', {}, 'Record'), el('p', {}, status(record), ...dated(record)),
      decisionBody(record),
      record.questions.length ? el('section', { 'aria-label': 'Knowledge questions' },
        el('h3', {}, 'Knowledge questions'), list(record.questions.map(({ label, href }) =>
          href ? link(label, href) : label + ' · Unresolved link'))) : null,
      record.affects.length ? el('section', { 'aria-label': 'Affected files', style: 'overflow-wrap: anywhere' },
        el('h3', {}, 'Affected files'), list(record.affects.map(path => el('code', {}, path)))) : null),
    changesPanel({ path: 'design/decisions/' + record.id + '.md' }));
}
