import { getRace, hasDesign, catalogGrid, destinations, regenerate } from './races.js';
import { api } from '../api.js';
import { display, el, empty, link, list, main } from '../dom.js';
import { asyncPanel } from '../components/panel.js';
import { missing } from '../components/page.js';
import { evolutionPart, loadEvolution } from '../components/building-evolution.js';

const types = { building: 'Building', research: 'Research', unit: 'Unit', hero: 'Hero gate' };

function connections(graph, tiers, cards) {
  const canvas = el('canvas', { 'aria-hidden': 'true', class: 'tech-tree-connections' });
  tiers.prepend(canvas);
  const desktop = matchMedia('(min-width: 701px)');
  const observer = new ResizeObserver(() => {
    if (!desktop.matches) return;
    const origin = canvas.getBoundingClientRect();
    if (!origin.width || !origin.height) return;
    canvas.width = Math.round(origin.width * devicePixelRatio);
    canvas.height = Math.round(origin.height * devicePixelRatio);
    const context = canvas.getContext('2d');
    if (!context) return;
    context.scale(canvas.width / origin.width, canvas.height / origin.height);
    context.strokeStyle = getComputedStyle(graph).color;
    context.globalAlpha = 0.5;
    for (const { item, node } of cards.values()) {
      const end = item.getBoundingClientRect();
      for (const requirement of node.requires) {
        const start = cards.get(requirement).item.getBoundingClientRect();
        const across = end.left > start.right;
        const x1 = (across ? start.right : start.left) - origin.left;
        const x2 = end.left - origin.left;
        const y1 = start.top + start.height / 2 - origin.top;
        const y2 = end.top + end.height / 2 - origin.top;
        const elbow = across ? (x1 + x2) / 2 : Math.min(x1, x2) - 8;
        context.beginPath();
        context.moveTo(x1, y1);
        context.lineTo(elbow, y1);
        context.lineTo(elbow, y2);
        context.lineTo(x2, y2);
        context.moveTo(x2 - 4, y2 - 3);
        context.lineTo(x2, y2);
        context.lineTo(x2 - 4, y2 + 3);
        context.stroke();
      }
    }
  });
  observer.observe(tiers);
}

function treeView(nodes) {
  const style = el('style', {}, `
    .tech-tree-graph { position: relative; overflow-x: auto; }
    .tech-tree-connections { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
    .tech-tree-tiers { position: relative; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(15rem, 1fr);
      min-width: max-content; gap: 1.5rem; padding: 0 .75rem; }
    .tech-tree-tier { width: 15rem; }
    .tech-tree-tier > ul { list-style: none; padding: 0; }
    .tech-tree-node { margin-block: .75rem; }
    .tech-tree-node p { margin-block: .35rem; }
    .tech-tree-node:target { outline: 2px solid currentColor; }
    @media (max-width: 700px) {
      .tech-tree-connections { display: none; }
      .tech-tree-tiers { display: block; min-width: 0; padding: 0; }
      .tech-tree-tier { width: auto; }
    }
  `);
  const groups = new Map();
  const cards = new Map();
  const byId = new Map(nodes.map(node => [node.id, node]));
  const anchor = id => 'tech-node-' + id;
  for (const node of nodes) {
    const label = node.href ? link(node.label, node.href) : node.label;
    const item = el('li', { class: 'tech-tree-node card', id: anchor(node.id), tabindex: '-1' },
      el('strong', {}, label), el('p', {}, types[node.type] + (node.shared ? ' · Shared' : '')),
      node.requires.length ? el('div', {}, 'Requires', list(node.requires.map(id =>
        link(byId.get(id).label, '#' + anchor(id))))) : null,
      node.unresolved.map(gate => el('p', { class: 'task-error' }, 'Unresolved requirement: ' + gate)));
    cards.set(node.id, { item, node });
    if (!groups.has(node.tier)) groups.set(node.tier, []);
    groups.get(node.tier).push(item);
  }
  const tiers = el('div', { class: 'tech-tree-tiers' }, [...groups].map(([tier, items]) =>
    el('section', { class: 'tech-tree-tier', 'aria-label': 'Tier ' + tier },
      el('h3', {}, 'Tier ' + tier), el('ul', { role: 'list' }, items))));
  const graph = el('div', { class: 'tech-tree-graph', tabindex: '0', role: 'group', 'aria-label': 'Tech tree dependencies' }, tiers);
  connections(graph, tiers, cards);
  return el('div', {}, style, graph);
}

function referencePanel(race) {
  return asyncPanel('WBC2 reference', null, async () => {
    const { rows, missing } = await api('/api/tech-tree/reference');
    if (missing) return regenerate();
    if (!rows.length) return empty('No WBC2 tech tree records available.');
    const selected = el('div');
    const select = el('select', { 'aria-label': 'WBC2 race' }, rows.map((row, index) =>
      el('option', { value: index }, row.race)));
    const match = rows.findIndex(row => row.race?.toLowerCase() === race.toLowerCase());
    select.selectedIndex = Math.max(0, match);
    function show() {
      selected.replaceChildren(display(rows[select.selectedIndex]?.buildings));
    }
    select.addEventListener('change', show);
    show();
    return el('div', {}, select, selected);
  }, 'Could not load WBC2 tech tree data.');
}

// Every building with its levels and upgrades, ours beside those of WBC2 (T624).
async function evolutionGrid(catalog) {
  const evolution = await loadEvolution(catalog.id);
  return catalogGrid(catalog, 'buildings', record => evolutionPart(catalog.id, record, evolution));
}

export default async function render({ race }) {
  const data = await api('/api/content');
  const owner = data.races.find(record => record.id === race);
  const catalog = await getRace(race);
  if (!owner || (catalog && !hasDesign(data, race))) {
    if (!catalog) {
      const { races } = await api('/api/navigation');
      const record = races.find(item => item.id === race);
      if (!record) return missing('Races', '/races');
      document.title = record.name + ' tech tree';
      main.append(el('h1', {}, document.title), regenerate());
      return;
    }
    document.title = catalog.name + ' tech tree';
    main.append(el('h1', {}, document.title), destinations(catalog), await evolutionGrid(catalog));
    return;
  }
  document.title = owner.name + ' tech tree · Warlords Hub';
  main.append(el('h1', {}, owner.name + ' tech tree'), link(owner.name, '/races/' + race),
    asyncPanel('Tech tree by tier', null, async () => {
      const { nodes } = await api('/api/tech-tree?race=' + encodeURIComponent(race));
      return nodes.length ? treeView(nodes) : empty('No building levels or units recorded in content/races/' + race + '/.');
    }, 'Could not load the tech tree.'),
    referencePanel(owner.name));
  if (catalog?.buildings.length) main.append(await evolutionGrid(catalog));
}
