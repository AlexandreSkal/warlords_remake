import { api } from '../api.js';
import { button, el, empty, main } from '../dom.js';
import { heading } from '../components/page.js';
import { field, image, provinceMap, raceColor, swatch } from '../components/province-map.js';

// WBC2 campaign map: regions come from campaign/regions.png, whose red channel
// holds the province index (255 outside any province).
const source = 'reverse-engineering/extracted/campaign.json';

export default async function render() {
  heading('Etheria (WBC2 campaign map)', source);
  const data = await api('/api/reference/campaign').catch(() => ({ missing: true, rows: [] }));
  const provinces = data.rows ?? [];
  if (data.missing || !provinces.length) {
    main.append(empty('No campaign data yet. Run reverse-engineering/scripts/parse_campaign.py game-files/wbc2 reverse-engineering/extracted.'));
    return;
  }
  main.append(el('p', {}, 'Each province of the WBC2 campaign gives its owner a bonus and tribute. '
    + 'Click a region, or pick it from the list, to see its details.'));

  let art, regions;
  try {
    [art, regions] = await Promise.all([image('/reference-assets/campaign/map.png'), image('/reference-assets/campaign/regions.png')]);
  } catch {
    main.append(empty('The campaign map images are missing. Run parse_campaign.py again.'));
    return;
  }
  const details = el('section', { class: 'etheria-details', 'aria-label': 'Province details', 'aria-live': 'polite' },
    empty('No province selected.'));
  const byRace = el('label', {}, el('input', { type: 'checkbox', checked: '' }), ' Colour by race');
  const select = el('select', { 'aria-label': 'Province' }, el('option', { value: '' }, 'Choose a province'),
    [...provinces].sort((a, b) => a.name.localeCompare(b.name))
      .map(item => el('option', { value: String(item.id) }, item.name)));
  const races = [...new Set(provinces.map(item => item.race).filter(Boolean))].sort();
  const legend = el('section', { class: 'etheria-legend', 'aria-label': 'Races' }, el('h2', {}, 'Where each race starts'),
    el('ul', {}, races.map(race => {
      const capital = provinces.find(item => item.capital && item.race === race);
      const count = provinces.filter(item => item.race === race).length;
      return el('li', {}, swatch(race), button(race, () => paint(race)),
        ` ${count} ${count === 1 ? 'province' : 'provinces'}`, capital ? [' · capital ', button(capital.name, () => choose(capital.id))] : null);
    })));
  let selected = null;
  let marked = null;
  const map = provinceMap({ art, regions, alt: 'Map of Etheria', nameOf: id => provinces[id]?.name, choose,
    fill(id, hovered) {
      const { race } = provinces[id];
      if (id === selected) return [255, 215, 0, 200];
      if (hovered || (marked && race === marked)) return [255, 255, 255, 130];
      return race && byRace.querySelector('input').checked ? [...raceColor(race), 70] : null;
    } });
  const paint = (race = null) => { marked = race; map.paint(); };
  main.append(el('div', { class: 'etheria-controls' }, select, byRace), el('div', { class: 'etheria' }, map.node, details), legend);

  function show(id) {
    const province = provinces[id];
    const neighbours = province.neighbours.map(n => provinces[n]).filter(Boolean);
    details.replaceChildren(el('h2', {}, province.name), el('p', {}, province.description),
      el('dl', {},
        field('Race at the start', province.race ? [swatch(province.race), ' ' + province.race] : null),
        field('Capital', province.capital ? 'Capital of the ' + province.race : null),
        field('Bonus', province.bonus),
        field('Tribute', province.tribute + (province.tribute === 1 ? ' crown' : ' crowns')),
        field('Battle rules', province.rules.length ? province.rules.join('; ') : null),
        field('Victory', province.victory.length ? province.victory.join('; ') : null),
        field('Neighbours', neighbours.length
          ? el('ul', { class: 'etheria-neighbours' }, neighbours.map(n => el('li', {}, button(n.name, () => choose(n.id)))))
          : null)));
  }

  function choose(id) {
    selected = id;
    select.value = id === null ? '' : String(id);
    if (id !== null) show(id);
    const url = new URL(location.href);
    if (id === null) url.searchParams.delete('province');
    else url.searchParams.set('province', provinces[id].name);
    history.replaceState(history.state, '', url);
    paint();
  }

  select.addEventListener('change', () => choose(select.value === '' ? null : Number(select.value)));
  byRace.addEventListener('change', () => paint());

  const wanted = new URLSearchParams(location.search).get('province');
  const start = provinces.find(item => item.name === wanted);
  if (start) choose(start.id);
  else paint();
}
