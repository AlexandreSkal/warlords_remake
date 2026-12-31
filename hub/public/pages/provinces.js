import { api } from '../api.js';
import { button, el, empty, link, main } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { emptyPage } from '../components/empty-page.js';
import { heading } from '../components/page.js';
import { field, image, raceColor, swatch } from '../components/province-map.js';
import { loadTable, realmList, slug } from '../components/realms.js';
import { zoomMap } from '../components/zoom-map.js';

// Our campaign map (T628): content/world/etheria.json, with the picture and the borders beside it.
const path = 'world/etheria.json';
const assets = '/world-assets/world/etheria/';

// The two pictures of the same land: the war map (T644) and the land from above (T631).
const looks = { war: ['War map', assets + 'war/map.jpg'], land: ['Satellite', assets + 'map.jpg'] };

const owner = province => province.capital ? province.owner + ', whose capital it is'
  : province.owner ?? 'Nobody at the start; defended by the ' + province.race;
const crowns = count => count + (count === 1 ? ' crown' : ' crowns');

export default async function render() {
  const data = await api('/api/world/provinces').catch(() => null);
  if (!data) return emptyPage({ title: 'Provinces of Etheria', subject: 'province data', path: 'content/' + path, task: 'T628' });
  heading('Provinces of Etheria', path, data.status === 'proposal');
  const { provinces, goals } = data;
  const byId = new Map(provinces.map(item => [item.id, item]));
  const { maps } = await api('/api/content').catch(() => ({ maps: [] }));
  const battlefield = item => {
    const level = item.battlefield ?? data.battlefield;
    const map = level && maps.find(entry => entry.level === level);
    return map ? link(map.name, '/world/maps/' + map.id) : level;
  };
  let selected = null;
  let marked = null;
  let map = null;

  main.append(el('p', {}, `${provinces.length} provinces, each one a stage. Click one on the map, or pick it from the list. `
    + 'A banner shows who holds a province, and what glitters can be attacked. Zoom with the wheel or the buttons, drag to move.'));
  const details = el('section', { class: 'etheria-details', 'aria-label': 'Province details', 'aria-live': 'polite' },
    empty('No province selected.'));
  const select = el('select', { 'aria-label': 'Province' }, el('option', { value: '' }, 'Choose a province'),
    [...provinces].sort((a, b) => a.name.localeCompare(b.name)).map(item => el('option', { value: item.id }, item.name)));
  const option = (text, checked) => el('label', {}, el('input', { type: 'checkbox', ...(checked && { checked: '' }) }), ' ' + text);
  const names = option('Names of the regions', false);
  const capitals = option('Names of the capitals', true);
  const flags = option('Banners', true);
  const reach = option('What can be attacked', true);
  const tint = option('Colour by holder', false);
  const on = node => node.querySelector('input').checked;
  const look = el('select', { 'aria-label': 'Picture' }, Object.entries(looks).map(([id, [name]]) => el('option', { value: id }, name)));
  const table = loadTable(provinces);
  const side = el('select', { 'aria-label': 'Play as' }, table.realms.map(realm => el('option', { value: realm.race }, realm.race)));
  if (table.realms.some(realm => realm.race === 'Humans')) side.value = 'Humans';
  const own = () => table.realms.find(realm => realm.race === side.value);
  const bannerOf = race => assets + `war/banner-${slug(race)}.png`;
  let open = new Set();
  const measure = () => { open = own() ? table.targets(own()) : new Set(); };
  measure();
  const menu = el('details', { class: 'etheria-view' }, el('summary', {}, 'View'),
    el('div', {}, names, capitals, flags, reach, tint, el('label', {}, 'Play as ', side), el('label', {}, 'Picture ', look)));
  const paint = (test = null) => { marked = test; map?.paint(); };

  const pictures = await Promise.all([api(assets + 'borders.json'), image(looks.war[1])]).catch(() => null);
  if (pictures) {
    map = zoomMap({ picture: looks.war[1], map: pictures[0], alt: 'Map of Etheria', provinces, choose, menu,
      castles: new Map(provinces.filter(item => item.capital).map(item => [item, assets + `war/castle-${slug(item.owner)}.png`])),
      banner(item) { const realm = table.holder(item); return realm && bannerOf(realm.race); },
      open: item => on(reach) && !marked && open.has(item),
      chosen: () => selected, sword: assets + 'war/sword.png',
      fill(item) {
        if (marked) return marked(item) ? [255, 226, 140, 0.45] : null;
        const holder = on(tint) ? table.holder(item) : null;
        return holder ? [...raceColor(holder.race), 0.4] : null;
      } });
    map.node.classList.add('war');
    look.addEventListener('change', () => {
      map.look(looks[look.value][1]);
      map.node.classList.toggle('war', look.value === 'war');
      paint(marked);
    });
    const written = () => {
      map.node.classList.toggle('no-names', !on(names));
      map.node.classList.toggle('no-capitals', !on(capitals));
      map.node.classList.toggle('no-banners', !on(flags));
    };
    names.addEventListener('change', written);
    capitals.addEventListener('change', written);
    flags.addEventListener('change', written);
    written();
  }

  const list = realmList(table, { banner: bannerOf,
    point: realm => paint(item => realm.lands.has(item)),
    undo() { table.undo(); changed(); },
    home() { table.home(); changed(); },
  });
  function changed(events) {
    measure();
    list.refresh(events);
    if (selected) show(selected);
    paint();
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
  main.append(el('div', { class: 'etheria-controls' }, select),
    el('div', { class: 'etheria' }, map ? map.node : empty('The pictures of the map are missing in content/world/etheria/.'), details), list.node, legend, stages);

  function show(item) {
    const { stage } = item;
    const holder = table.holder(item);
    const attack = open.has(item) ? button('Attack with the ' + side.value, () => { changed(table.attack(own(), item)); select.focus(); }) : null;
    const ways = [...item.land.map(id => [id, '']), ...item.sea.map(id => [id, ' (by sea)'])];
    details.replaceChildren(...[
      el('div', { class: 'section-heading' }, el('h2', {}, item.name), commentButton(path, 'provinces.' + provinces.indexOf(item), item.name)),
      item.description ? el('p', {}, item.description) : null,
      attack,
      el('dl', {},
        field('At the start', [swatch(item.race), ' ' + owner(item)]),
        field('Holder', holder ? [el('img', { src: bannerOf(holder.race), alt: '', width: 16, height: 24 }), ' Held by the ' + holder.race] : 'Nobody'),
        field('Idea of the stage', stage.idea),
        field('Goal', goals[stage.goal]),
        field('Rules', stage.rules.join('; ')),
        field('Victory in WBC2', stage.victory.join('; ')),
        field('Bonus', item.bonus?.text ?? 'None'),
        field('Tribute', crowns(item.tribute)),
        field('Battlefield', battlefield(item)),
        field('Climate', item.climate),
        field('Neighbours', el('ul', { class: 'etheria-neighbours' }, ways.map(([id, how]) =>
          el('li', {}, button(byId.get(id).name + how, () => choose(byId.get(id))))))))].filter(Boolean));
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
  for (const node of [tint, reach]) node.addEventListener('change', () => paint());
  side.addEventListener('change', () => changed());
  const start = byId.get(new URLSearchParams(location.search).get('province'));
  if (start) choose(start);
  else paint();
}
