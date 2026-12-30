import { api } from '../api.js';
import { button, el, empty, main } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { emptyPage } from '../components/empty-page.js';
import { heading } from '../components/page.js';
import { field, image, raceColor, swatch } from '../components/province-map.js';
import { zoomMap } from '../components/zoom-map.js';

// Our campaign map (T628): content/world/etheria.json, with the picture and the borders beside it.
const path = 'world/etheria.json';
const assets = '/world-assets/world/etheria/';

const owner = province => province.capital ? province.owner + ', whose capital it is'
  : province.owner ?? 'Nobody at the start; defended by the ' + province.race;
const crowns = count => count + (count === 1 ? ' crown' : ' crowns');

export default async function render() {
  const data = await api('/api/world/provinces').catch(() => null);
  if (!data) return emptyPage({ title: 'Provinces of Etheria', subject: 'province data', path: 'content/' + path, task: 'T628' });
  heading('Provinces of Etheria', path, data.status === 'proposal');
  const { provinces, goals } = data;
  const byId = new Map(provinces.map(item => [item.id, item]));
  let selected = null;
  let marked = null;
  let map = null;

  main.append(el('p', {}, `${provinces.length} provinces, each one a stage. Click one on the map, or pick it from the list. `
    + 'The chosen province is gold and its neighbours are white. Zoom with the wheel or the buttons, drag to move.'));
  const details = el('section', { class: 'etheria-details', 'aria-label': 'Province details', 'aria-live': 'polite' },
    empty('No province selected.'));
  const select = el('select', { 'aria-label': 'Province' }, el('option', { value: '' }, 'Choose a province'),
    [...provinces].sort((a, b) => a.name.localeCompare(b.name)).map(item => el('option', { value: item.id }, item.name)));
  const tint = el('label', {}, el('input', { type: 'checkbox', checked: '' }), ' Colour by race');
  const names = el('label', {}, el('input', { type: 'checkbox', checked: '' }), ' Names');
  const paint = (test = null) => { marked = test; map?.paint(); };

  const pictures = await Promise.all([api(assets + 'borders.json'), image(assets + 'map.jpg')]).catch(() => null);
  if (pictures) {
    map = zoomMap({ picture: assets + 'map.jpg', map: pictures[0], alt: 'Map of Etheria', provinces, choose,
      fill(item) {
        if (item === selected) return [255, 215, 0, 0.55];
        if (marked?.(item)) return [255, 255, 255, 0.5];
        if (selected && !marked && [...selected.land, ...selected.sea].includes(item.id)) return [255, 255, 255, 0.3];
        return tint.querySelector('input').checked ? [...raceColor(item.race), 0.22] : null;
      } });
    names.querySelector('input').addEventListener('change', event => map.node.classList.toggle('no-names', !event.target.checked));
  }

  const count = test => provinces.filter(test).length;
  const races = [...new Set(provinces.map(item => item.race))].sort();
  const legend = el('section', { class: 'etheria-legend', 'aria-label': 'Races' }, el('h2', {}, 'Who defends what'),
    el('ul', {}, races.map(race => {
      const capital = provinces.find(item => item.capital && item.owner === race);
      return el('li', {}, swatch(race), button(race, () => paint(item => item.race === race)), ' ' + count(item => item.race === race),
        capital ? [' · capital ', button(capital.name, () => choose(capital))] : null);
    })),
    el('h2', {}, 'Goals'),
    el('ul', {}, Object.entries(goals).map(([id, about]) =>
      el('li', {}, button(about, () => paint(item => item.stage.goal === id)), ' ' + count(item => item.stage.goal === id)))));
  const stages = el('section', { class: 'etheria-stages', 'aria-label': 'All stages' }, el('h2', {}, 'All stages'),
    el('table', {}, el('thead', {}, el('tr', {}, ['Province', 'Defended by', 'Goal', 'Idea'].map(title => el('th', { scope: 'col' }, title)))),
      el('tbody', {}, races.flatMap(race => provinces.filter(item => item.race === race)
        .sort((a, b) => b.capital - a.capital || a.name.localeCompare(b.name))
        .map(item => el('tr', {}, el('td', {}, button(item.name, () => { choose(item); details.scrollIntoView({ block: 'nearest' }); })),
          el('td', {}, swatch(race), ' ' + race), el('td', {}, goals[item.stage.goal]), el('td', {}, item.stage.idea)))))));
  main.append(el('div', { class: 'etheria-controls' }, select, tint, names),
    el('div', { class: 'etheria' }, map ? map.node : empty('The pictures of the map are missing in content/world/etheria/.'), details), legend, stages);

  function show(item) {
    const { stage } = item;
    const ways = [...item.land.map(id => [id, '']), ...item.sea.map(id => [id, ' (by sea)'])];
    details.replaceChildren(
      el('div', { class: 'section-heading' }, el('h2', {}, item.name), commentButton(path, 'provinces.' + provinces.indexOf(item), item.name)),
      item.description ? el('p', {}, item.description) : null,
      el('dl', {},
        field('Owner', [swatch(item.race), ' ' + owner(item)]),
        field('Idea of the stage', stage.idea),
        field('Goal', goals[stage.goal]),
        field('Rules', stage.rules.join('; ')),
        field('Victory in WBC2', stage.victory.join('; ')),
        field('Bonus', item.bonus?.text ?? 'None'),
        field('Tribute', crowns(item.tribute)),
        field('Climate', item.climate),
        field('Neighbours', el('ul', { class: 'etheria-neighbours' }, ways.map(([id, how]) =>
          el('li', {}, button(byId.get(id).name + how, () => choose(byId.get(id)))))))));
  }

  function choose(item) {
    selected = item ?? null;
    select.value = selected?.id ?? '';
    if (selected) {
      show(selected);
      map?.reveal(selected);
    }
    const url = new URL(location.href);
    if (selected) url.searchParams.set('province', selected.id);
    else url.searchParams.delete('province');
    history.replaceState(history.state, '', url);
    paint();
  }

  select.addEventListener('change', () => choose(byId.get(select.value)));
  tint.addEventListener('change', () => paint());
  const start = byId.get(new URLSearchParams(location.search).get('province'));
  if (start) choose(start);
  else paint();
}
