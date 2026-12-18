import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { heading } from '../components/page.js';

const svgNs = 'http://www.w3.org/2000/svg';

function svg(tag, attrs, ...children) {
  const node = document.createElementNS(svgNs, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  node.append(...children);
  return node;
}

const focusRegion = id => () => document.getElementById('region-' + id)?.focus();

// A screen-sized SVG; each region is a link to its description below.
function wireframe(screen, regions, { label, linked = true }) {
  const font = Math.round(screen.height / 40);
  const drawing = svg('svg', {
    // A drawing with links is a group, so screen readers keep the links; a plain drawing is an image.
    viewBox: `0 0 ${screen.width} ${screen.height}`, role: linked ? 'group' : 'img', 'aria-label': label,
    class: 'layout-wireframe',
  }, svg('rect', { width: screen.width, height: screen.height, class: 'layout-screen' }),
  svg('text', { x: screen.width / 2, y: screen.height * 0.42, 'text-anchor': 'middle', class: 'layout-field',
    'font-size': font * 1.4 }, 'Battlefield'));
  for (const region of regions) {
    const [x, y, width, height] = region.box;
    const name = region.short ?? region.name;
    const size = Math.max(10, Math.min(font, height * 0.45, (width / name.length) * 1.7));
    const shape = [
      svg('rect', { x, y, width, height, rx: 4, class: 'layout-region' }),
      svg('text', { x: x + width / 2, y: y + height / 2, 'text-anchor': 'middle', 'dominant-baseline': 'middle',
        'font-size': size, class: 'layout-label' }, name),
    ];
    if (!linked) { drawing.append(...shape); continue; }
    const anchor = svg('a', { href: '#region-' + region.id, 'aria-label': region.name }, ...shape);
    anchor.addEventListener('click', focusRegion(region.id));
    drawing.append(anchor);
  }
  return drawing;
}

const place = ([x, y, w, h]) => [`${x}, ${y}`, `${w} × ${h}`];

function citation(source, value) {
  if (!value) return el('li', {}, 'No ' + source + ' region');
  return el('li', {}, link(source + ': ' + value.label, value.href), ' (' + value.screenTitle + ')');
}

function regionArticle(region, resolutions) {
  const items = (title, values, wrap = text => text) => values.length
    ? [el('h4', {}, title), el('ul', {}, values.map(value => el('li', {}, wrap(value))))]
    : [];
  return el('article', { id: 'region-' + region.id, class: 'panel layout-region-card', tabindex: -1 },
    el('h3', {}, region.name),
    el('div', { class: 'ui-table-wrap' }, el('table', {},
      el('caption', {}, 'Position of ' + region.name),
      el('thead', {}, el('tr', {}, ['Resolution', 'Position (x, y)', 'Size (w × h)'].map(text => el('th', { scope: 'col' }, text)))),
      el('tbody', {}, resolutions.map(screen => el('tr', {},
        el('th', { scope: 'row' }, screen.id), ...place(region.boxes[screen.id]).map(text => el('td', {}, text))))))),
    ...items('Contents', region.contents),
    ...(region.states ? [el('div', { class: 'layout-states' }, region.states.map(state => el('section', {},
      el('h4', {}, state.name), el('ul', {}, state.contents.map(text => el('li', {}, text))))))] : []),
    ...items('Interactions', region.interactions),
    ...items('Keys', region.keys, key => {
      const [keys, ...action] = key.split(': ');
      return action.length ? [el('kbd', {}, keys), ' ' + action.join(': ')] : el('kbd', {}, key);
    }),
    el('h4', {}, 'Inspired by'),
    el('ul', {}, citation('WBC2', region.wbc2), citation('AoE2', region.aoe2)),
    el('p', {}, el('strong', {}, 'Why: '), region.compare.why));
}

function compareTable(layout, approved) {
  const [first] = layout.resolutions;
  const [before, after] = approved ? ['Before ' + layout.task, 'Classic UI'] : ['Current Warlords', 'proposal'];
  return el('div', { class: 'ui-table-wrap' }, el('table', { class: 'layout-compare' },
    el('caption', {}, `${before}, ${after}, WBC2 and AoE2`),
    el('thead', {}, el('tr', {}, ['Region', before, (approved ? 'Classic UI' : 'Proposal') + ' (' + first.id + ')', 'WBC2', 'AoE2', 'Why']
      .map(text => el('th', { scope: 'col' }, text)))),
    el('tbody', {}, layout.regions.map(region => el('tr', {},
      el('th', { scope: 'row' }, link(region.name, '#region-' + region.id)),
      el('td', {}, region.compare.current),
      el('td', {}, place(region.boxes[first.id]).join(' · ')),
      el('td', {}, region.compare.wbc2),
      el('td', {}, region.compare.aoe2),
      el('td', {}, region.compare.why))))));
}

function currentSection(current) {
  return el('section', { class: 'panel', 'aria-labelledby': 'current' },
    el('h2', { id: 'current' }, 'Current game'),
    el('p', {}, current.captured + '. Boxes in window pixels.'),
    el('div', { class: 'ui-compare' }, current.screenshots.map(({ src, alt }) =>
      el('figure', {}, el('img', { src, alt, width: current.screen.width, height: current.screen.height, class: 'layout-shot' }),
        el('figcaption', {}, alt)))),
    el('figure', {}, wireframe(current.screen, current.regions, { label: 'Current HUD at ' + current.screen.id, linked: false }),
      el('figcaption', {}, 'Current HUD regions; overlaps are visible as crossing boxes.')),
    el('div', { class: 'ui-table-wrap' }, el('table', {},
      el('caption', {}, 'Current HUD inventory'),
      el('thead', {}, el('tr', {}, ['Region', 'Position (x, y)', 'Size (w × h)', 'Code', 'Notes'].map(text => el('th', { scope: 'col' }, text)))),
      el('tbody', {}, current.regions.map(region => el('tr', {},
        el('th', { scope: 'row' }, region.name), ...place(region.box).map(text => el('td', {}, text)),
        el('td', {}, region.source), el('td', {}, region.notes)))))),
    el('h3', {}, 'Missing today'), el('ul', {}, current.missing.map(text => el('li', {}, text))));
}

function keyTable(rows) {
  return el('section', { class: 'panel', 'aria-labelledby': 'keys' },
    el('h2', { id: 'keys' }, 'Keys'),
    el('div', { class: 'ui-table-wrap' }, el('table', {},
      el('caption', {}, 'Keys'),
      el('thead', {}, el('tr', {}, ['Key', 'Action', 'Where'].map(text => el('th', { scope: 'col' }, text)))),
      el('tbody', {}, rows.map(({ key, action, where }) => el('tr', {},
        el('th', { scope: 'row' }, el('kbd', {}, key)), el('td', {}, action), el('td', {}, where)))))));
}

function screenshots(shots) {
  return el('section', { class: 'panel', 'aria-labelledby': 'shots' },
    el('h2', { id: 'shots' }, 'In game'),
    el('p', {}, 'Captured by game/capture_hud.gd under a headless gamescope.'),
    el('div', { class: 'ui-compare' }, shots.map(({ src, alt, width, height }) =>
      el('figure', {}, el('img', { src, alt, width, height, class: 'layout-shot' }), el('figcaption', {}, alt)))));
}

export default async function gameUiLayout() {
  main.append(link('UI', '/game/ui'));
  const { layout, errors } = await api('/api/ui/layout');
  const approved = layout?.status === 'approved';
  heading(!layout || approved ? 'Classic UI layout' : 'UI layout proposal');
  if (!layout) return main.append(empty('No layout yet. Add content/ui/layout.json.'));
  main.append(el('p', { role: 'status', class: approved ? '' : 'draft' }, approved
    ? 'Approved by the owner (' + layout.task + ').'
    : 'Proposal (' + layout.task + ') · waiting for owner approval before it is built in Godot.'));
  if (errors.length) {
    main.append(el('div', { class: 'empty', role: 'alert' }, 'The layout file has errors: ',
      el('ul', {}, errors.map(({ field, message }) => el('li', {}, field + ': ' + message)))));
  }
  main.append(el('p', {}, layout.summary),
    el('nav', { 'aria-label': 'Sections' }, el('ul', {},
      el('li', {}, link('Wireframes', '#wireframes')), el('li', {}, link('Regions', '#regions')),
      ...(layout.keyTable ? [el('li', {}, link('Keys', '#keys'))] : []),
      ...(layout.screenshots ? [el('li', {}, link('In game', '#shots'))] : []),
      el('li', {}, link('Side by side', '#compare')),
      ...(layout.current ? [el('li', {}, link('Current game', '#current'))] : []),
      el('li', {}, link('Open questions', '#questions')))),
    el('section', { class: 'panel', 'aria-labelledby': 'wireframes' },
      el('h2', { id: 'wireframes' }, 'Wireframes'),
      el('p', {}, 'Select a region to read its contents, keys and references.'),
      layout.resolutions.map(screen => el('figure', { 'aria-label': 'Wireframe at ' + screen.id },
        wireframe(screen, layout.regions.map(region => ({ ...region, box: region.boxes[screen.id] })),
          { label: (approved ? 'HUD at ' : 'Proposed HUD at ') + screen.id }),
        el('figcaption', {}, screen.id + ' · ' + layout.regions.length + ' regions')))),
    el('section', { 'aria-labelledby': 'regions' },
      el('h2', { id: 'regions' }, 'Regions'),
      layout.regions.map(region => regionArticle(region, layout.resolutions))),
    ...(layout.keyTable ? [keyTable(layout.keyTable)] : []),
    ...(layout.screenshots ? [screenshots(layout.screenshots)] : []),
    el('section', { class: 'panel', 'aria-labelledby': 'compare' },
      el('h2', { id: 'compare' }, 'Side by side'),
      el('p', {}, 'Reference pages: ', link('WBC2 user interface', '/reference/ui'), ' · ',
        link('AoE2 user interface', '/reference/aoe2/ui')),
      compareTable(layout, approved)),
    ...(layout.current ? [currentSection(layout.current)] : []),
    el('section', { class: 'panel', 'aria-labelledby': 'questions' },
      el('h2', { id: 'questions' }, 'Open questions'),
      el('ol', {}, layout.questions.map(({ question, recommendation }) => el('li', {},
        el('p', {}, question), el('p', {}, el('strong', {}, 'Recommended: '), recommendation))))));
}
