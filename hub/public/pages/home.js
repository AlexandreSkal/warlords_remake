import { api } from '../api.js';
import { main, el, link, list, empty } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';

function itemsOrEmpty(items, message) {
  return items.length ? list(items) : empty(message);
}

export default function renderHome() {
  heading('Warlords Hub', 'content/');
  main.append(
    asyncPanel('Tasks needing the owner', null, async () => {
      const tasks = (await api('/api/tasks')).filter(task => task.category === 'Todo by user');
      return itemsOrEmpty(tasks.map(task => [
        link(task.id + ' · ' + task.title, '/production/tasks/' + task.id),
        task.owner_action && el('p', {}, task.owner_action),
      ]), 'No tasks need an owner decision.');
    }, 'Could not load tasks.'),
    asyncPanel('Pending comments', null, async () => {
      const pending = (await api('/api/feedback')).filter(comment => comment.status === 'pending');
      return link(pending.length + ' pending', '/production/feedback?status=pending');
    }, 'Could not load comments.'),
    asyncPanel('Design status', null, async () => {
      const { races, units, buildings, worlds, maps, decisions, modelGaps } = await api('/api/content?dashboard=1');
      const drafts = [...races, ...units, ...buildings, ...worlds, ...maps].filter(record => record.draft);
      const openDecisions = decisions.filter(decision => decision.status === 'open');
      return el('div', {},
        el('p', {}, drafts.length + ' draft entities'),
        el('p', {}, link(openDecisions.length + (openDecisions.length === 1 ? ' open decision' : ' open decisions'), '/design/decisions')),
        itemsOrEmpty(modelGaps.map(gap => link(gap.name + ' · ' + gap.problem, '/races/' + gap.race + '/units/' + gap.unit + '#model')),
          'No model or clip gaps.'));
    }, 'Could not load design status.'),
    asyncPanel('Content validation', null, async () => {
      const { errors, warnings } = await api('/api/validate');
      return el('div', {}, el('p', {}, errors.length + ' errors · ' + warnings.length + ' warnings'),
        itemsOrEmpty(errors.map(error => error.path + ' · ' + error.message), 'No validator errors.'));
    }, 'Could not validate content.'),
    el('section', { class: 'panel', 'aria-labelledby': 'what-moved' },
      el('h2', { id: 'what-moved' }, 'What moved'),
      list([
        ['Game Design', 'Vision', '/design/vision'],
        ['Design rosters', 'Races', '/races'],
        ['Level Design', 'World', '/world'],
        ['3D Models', 'Assets', '/production/assets'],
        ['Game structure', 'Design guide', '/guide'],
        ['Task board', 'Tasks', '/production/tasks'],
      ].map(([before, label, url]) => [before + ' → ', link(label, url)]))));
}
