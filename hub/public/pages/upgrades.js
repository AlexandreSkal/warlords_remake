// The pictures of the upgrades of a whole civilization (T553): what is made, beside the
// WBC2 ones, and what is missing. A building without art shows only the originals.
import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { artUrl } from '../art-data.js';
import { heading } from '../components/page.js';
import { loadRuns, whileVisible } from '../components/runs.js';
import { upgradeCards, upgradeWork } from '../components/upgrades.js';

const nameOf = race => race.split('-').map(word => word[0].toUpperCase() + word.slice(1)).join(' ');

// Buildings with art: with nothing drawn yet the page opens where there is something to draw.
const begun = entry => entry.buildings.filter(building => building.unit).length;

export default async function render() {
  heading('Upgrades');
  main.append(el('p', { class: 'muted' }, 'What the cards of the game show for researches and next levels, drawn from the WBC2 pictures. They are made along with the concept of each building and go into the game without an approval.'));
  const asked = new URLSearchParams(location.search).get('race');
  let races = (await api('/api/upgrades')).races;
  if (!races.length) return main.append(empty('No upgrades found. Run reverse-engineering/scripts/build_upgrades.py.'));
  let race = races.find(entry => entry.id === asked)?.id ?? races.reduce((best, entry) => (entry.made - best.made || begun(entry) - begun(best)) > 0 ? entry : best).id;
  const select = el('select', { id: 'upgrades-race' });
  const board = el('div');
  let shown = '';
  async function draw(pressed) {
    const [found, runs] = await Promise.all([api('/api/upgrades'), loadRuns().catch(() => ({ runs: [], paired: false }))]);
    const now = JSON.stringify([race, found, runs]);
    // A note being typed or a message being read stays.
    if (now === shown || (!pressed && board.querySelector('details[open]'))) return;
    shown = now;
    races = found.races;
    select.replaceChildren(...races.map(entry => el('option', { value: entry.id }, nameOf(entry.id) + ' (' + entry.made + ' of ' + entry.total + ')')));
    select.value = race;
    board.replaceChildren(...races.find(entry => entry.id === race).buildings.map(building => {
      const { name } = building;
      const art = building.unit && { race, unit: building.unit };
      const run = art && runs.runs.find(entry => entry.track === 'upgrades' && entry.race === race && entry.unit === art.unit);
      return el('section', { class: 'panel', 'aria-label': name }, el('h2', {}, art ? link(name, artUrl(race, art.unit) + '#upgrades') : name),
        el('p', { class: 'muted' }, building.made + ' of ' + building.total + (art || building.state === 'done' ? '' : '. They come when you start this building.')),
        upgradeCards(building.items), ...(art ? upgradeWork(art, building, { run, paired: runs.paired, done: () => draw(true) }) : []));
    }));
  }
  select.addEventListener('change', () => {
    race = select.value;
    history.replaceState(history.state, '', '?race=' + race);
    void draw(true);
  });
  main.append(el('div', { class: 'edit-field' }, el('label', { for: 'upgrades-race' }, 'Civilization'), select), board);
  await draw(true);
  whileVisible(() => draw().catch(() => {}));
}
