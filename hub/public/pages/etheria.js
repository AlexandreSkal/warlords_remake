import { api } from '../api.js';
import { button, el, empty, main } from '../dom.js';
import { heading } from '../components/page.js';

// WBC2 campaign map: regions come from campaign/regions.png, whose red channel
// holds the province index (255 outside any province).
const source = 'reverse-engineering/extracted/campaign.json';
const raceColors = {
  Humans: [64, 120, 255], Dwarves: [200, 140, 60], Undead: [150, 150, 170], Barbarians: [220, 70, 50],
  Minotaurs: [140, 60, 30], Orcs: [70, 170, 60], 'High Elves': [240, 240, 120], 'Wood Elves': [30, 110, 40],
  'Dark Elves': [130, 60, 170], Fey: [240, 120, 220], 'Dark Dwarves': [60, 60, 60], Daemons: [200, 0, 40],
};

function image(src) {
  return new Promise((resolve, reject) => {
    const node = new Image();
    node.onload = () => resolve(node);
    node.onerror = () => reject(new Error('Could not load ' + src));
    node.src = src;
  });
}

function swatch(race) {
  const [r, g, b] = raceColors[race] ?? [128, 128, 128];
  return el('span', { class: 'etheria-swatch', style: `background: rgb(${r} ${g} ${b})`, 'aria-hidden': 'true' });
}

function field(label, value) {
  return value === null || value === undefined || value === '' ? null
    : el('div', {}, el('dt', {}, label), el('dd', {}, value));
}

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
  const { width, height } = art;
  const probe = document.createElement('canvas');
  probe.width = width;
  probe.height = height;
  const probeContext = probe.getContext('2d', { willReadFrequently: true });
  probeContext.drawImage(regions, 0, 0);
  const index = probeContext.getImageData(0, 0, width, height).data;

  const canvas = el('canvas', { width, height, class: 'etheria-overlay', 'aria-hidden': 'true' });
  const context = canvas.getContext('2d');
  const map = el('div', { class: 'etheria-map' }, el('img', { src: art.src, alt: 'Map of Etheria', width, height }), canvas);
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
      return el('li', {}, swatch(race), button(race, () => paint(null, race)),
        ` ${count} ${count === 1 ? 'province' : 'provinces'}`, capital ? [' · capital ', button(capital.name, () => choose(capital.id))] : null);
    })));
  main.append(el('div', { class: 'etheria-controls' }, select, byRace), el('div', { class: 'etheria' }, map, details), legend);

  let selected = null;
  let hovered = null;
  function paint(highlight = null, race = null) {
    const frame = context.createImageData(width, height);
    const tint = byRace.querySelector('input').checked;
    for (let i = 0; i < width * height; i++) {
      const id = index[i * 4];
      if (id === 255) continue;
      const province = provinces[id];
      const o = i * 4;
      if (id === selected || id === highlight || (race && province?.race === race)) {
        frame.data.set(id === selected ? [255, 215, 0, 200] : [255, 255, 255, 130], o);
      } else if (tint && province?.race) {
        frame.data.set([...raceColors[province.race] ?? [128, 128, 128], 70], o);
      }
    }
    context.putImageData(frame, 0, 0);
  }

  function at(event) {
    const box = canvas.getBoundingClientRect();
    const x = Math.floor((event.clientX - box.left) * width / box.width);
    const y = Math.floor((event.clientY - box.top) * height / box.height);
    if (x < 0 || y < 0 || x >= width || y >= height) return null;
    const id = index[(y * width + x) * 4];
    return id === 255 || !provinces[id] ? null : id;
  }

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

  canvas.addEventListener('pointermove', event => {
    const id = at(event);
    if (id === hovered) return;
    hovered = id;
    canvas.title = id === null ? '' : provinces[id].name;
    canvas.style.cursor = id === null ? '' : 'pointer';
    paint(id);
  });
  canvas.addEventListener('pointerleave', () => { hovered = null; paint(); });
  canvas.addEventListener('click', event => {
    const id = at(event);
    if (id !== null) choose(id);
  });
  select.addEventListener('change', () => choose(select.value === '' ? null : Number(select.value)));
  byRace.addEventListener('change', () => paint());

  const wanted = new URLSearchParams(location.search).get('province');
  const start = provinces.find(item => item.name === wanted);
  if (start) choose(start.id);
  else paint();
}
