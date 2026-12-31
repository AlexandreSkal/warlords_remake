import { icon } from '../components/icon.js';
import { api } from '../api.js';
import { button, main, el, link, list, empty } from '../dom.js';
import { heading } from '../components/page.js';
import { standardWarning } from '../components/unit-standard.js';
import { asyncPanel } from '../components/panel.js';

function section(name, items, fallback) {
  return el('section', { class: 'panel', 'aria-label': name }, el('h2', {}, name),
    items.length ? list(items) : empty(fallback));
}

function taskLink(task) {
  return link(task.id + ' · ' + task.title, '/production/tasks/' + task.id);
}

function tile(name, href, details, symbol) {
  return el('a', { class: 'card', href }, el('strong', {}, icon(symbol), name), el('span', {}, details));
}

export default async function renderHome() {
  heading('Warlords Hub', 'content/');
  main.append(asyncPanel('Game at a glance', null, async () => {
    const [data, navigation] = await Promise.all([api('/api/content'), api('/api/navigation')]);
    return el('div', { class: 'cards' },
      tile('3D Models', '/races', navigation.races.length + ' races · ' + data.buildings.length + ' buildings · ' + data.units.length + ' units', 'models'),
      tile('UI', '/game/ui', (data.ui?.length ?? 0) + ' elements', 'ui'),
      tile('Maps', '/world', data.maps.filter(map => !map.draft).length + ' maps of the game · the campaign of Etheria', 'world'));
  }, 'Could not load game counts.'));
  const [board, comments, warning] = await Promise.all([
    api('/api/home').catch(() => null), api('/api/feedback').catch(() => null), standardWarning(),
  ]);
  if (warning) main.append(warning);
  const needs = [];
  if (board?.owner.length) {
    const tasks = board.owner.sort((a, b) => Number(b.id.slice(1)) - Number(a.id.slice(1)));
    const size = 5;
    let start = 0;
    const rows = el('ul');
    const count = el('span', { role: 'status' });
    const previous = button('Previous', () => show(start - size));
    const next = button('Next', () => show(start + size));
    function show(offset) {
      start = offset;
      const page = tasks.slice(start, start + size);
      rows.replaceChildren(...page.map(task => el('li', {}, taskLink(task),
        task.owner_action && ' — ' + task.owner_action)));
      previous.disabled = start === 0;
      next.disabled = start + size >= tasks.length;
      count.textContent = (start + 1) + '–' + (start + page.length) + ' of ' + tasks.length;
    }
    show(0);
    needs.push(rows, el('div', { class: 'section-heading' },
      tasks.length > size ? [previous, count, next] : null, link('All tasks', '/production/tasks')));
  }
  const pending = comments?.filter(item => item.status === 'pending').length;
  if (pending) needs.push(link(pending + (pending === 1 ? ' pending comment' : ' pending comments'),
    '/production/feedback?status=pending'));
  if (!comments) needs.push(empty('Could not load feedback.'));
  if (!board) needs.push(empty('Could not load task and milestone data.'));
  if (needs.length) main.append(el('section', { class: 'panel', 'aria-label': 'Needs you' }, el('h2', {}, 'Needs you'), ...needs));
  if (board) main.append(
    section('Recently done', board.recent.map(row => row.id ? taskLink(row) : row.title), 'No milestones yet.'),
    section('Next up', board.next.map(task => [taskLink(task), ' ', el('span', { class: 'badge-open' }, task.status)]),
      'No tasks ready.'));
  const report = await api('/api/validate').catch(() => null);
  if (!report) main.append(empty('Could not check content.'));
  else if (report.errors.length) main.append(el('p', {}, link(report.errors.length +
    (report.errors.length === 1 ? ' validation error' : ' validation errors'), '/api/validate')));
}
