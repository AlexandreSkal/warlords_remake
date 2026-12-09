import { el, empty, link, list, main, valueText } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';

const index = '/production/playtests';

function noteBody(note) {
  const decisions = note.decisions.map(id => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id)
    ? link(id, '/design/decisions/' + id) : id);
  const article = el('article', { class: 'markdown', 'aria-label': 'Playtest notes' });
  article.innerHTML = note.html;
  return el('div', {}, el('dl', {},
    el('dt', {}, 'Date'), el('dd', {}, note.date),
    el('dt', {}, 'Build'), el('dd', {}, valueText(note.build)),
    el('dt', {}, 'Races'), el('dd', {}, valueText(note.races.join(', '))),
    el('dt', {}, 'Result'), el('dd', {}, valueText(note.result)),
    el('dt', {}, 'Decisions'), el('dd', {}, decisions.length ? list(decisions) : valueText(null))),
  article);
}

export default function render({ playtest }) {
  heading('Playtests');
  const controls = playtest ? link('All playtests', index) : null;
  main.append(asyncPanel(playtest ? 'Playtest details' : 'Playtest notes', controls, async () => {
    const response = await fetch('/api/playtests' + (playtest ? '/' + encodeURIComponent(playtest) : ''));
    if (response.status === 404) return empty('Playtest not found in content/playtests/.');
    if (!response.ok) throw new Error('Could not load playtests.');
    const data = await response.json();
    if (playtest) {
      const title = main.querySelector('h1');
      title.textContent = data.title;
      document.title = data.title + ' \u00b7 Warlords Hub';
      return noteBody(data);
    }
    return data.length ? list(data.map(note => el('span', {},
      link(note.title, index + '/' + note.id), ' ', el('time', { datetime: note.date }, note.date))))
      : empty('No playtest notes in content/playtests/. Add a dated Markdown file with build, races, result and decisions.');
  }, 'Could not load playtests.'));
}
