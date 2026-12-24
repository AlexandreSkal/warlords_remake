// The canvas of every game mechanic, by segment (T251).
import { api } from '../api.js';
import { button, el, empty, link, main } from '../dom.js';
import { createCanvas, svg } from '../components/canvas.js';
import { heading } from '../components/page.js';
import { box, card, countStates, filterMap, layoutMap, linksOf, neighbour, refOf } from '../mechanics-map.js';

const decisions = {
  open: { sign: '?', label: 'Open question', inGame: 'Not decided yet.' },
  same: { sign: '=', label: 'Same as WBC2', inGame: 'Yes, the same as WBC2.' },
  changed: { sign: '≠', label: 'Changed', inGame: 'Yes, with our own changes.' },
  own: { sign: '★', label: 'Our own', inGame: 'Yes, our own rule.' },
  later: { sign: '»', label: 'Later', inGame: 'Yes, but later.' },
  unused: { sign: '✕', label: 'Not used', inGame: 'No, we do not want it.' },
};
const states = {
  done: { label: 'In Unreal', built: 'Yes.' },
  partial: { label: 'Partly in Unreal', built: 'Partly.' },
  none: { label: 'Not in Unreal', built: 'Not yet.' },
};
const origins = { wbc2: 'WBC2', aoe2: 'Age of Empires II', own: 'Ours' };
const certainties = { confirmed: 'Confirmed in the program or its data', observed: 'Seen in play', manual: 'From the manual', guess: 'A guess' };
const farScale = 0.6; // under it a card shows only its sign and a large name

let map; // { segments, missing, problems }
let links;
let filter; // what filterMap takes
let layout;
let selected; // ref of the chosen mechanic, or null
let focused; // ref of the card Tab stops at
let ui;

const sign = text => el('span', { class: 'map-sign', 'aria-hidden': 'true' }, text);
// A full, half or empty circle. Fonts draw the half one too small.
const dot = state => el('span', { class: 'map-dot map-dot-' + state, 'aria-hidden': 'true' });
const lowerFirst = text => text[0].toLowerCase() + text.slice(1);
const plural = (count, word) => count + ' ' + word + (count === 1 ? '' : 's');
const everything = () => map.segments.flatMap(segment => segment.mechanics.map(mechanic => ({ ref: refOf(segment, mechanic), segment, mechanic })));
const find = ref => everything().find(entry => entry.ref === ref);
const cardNode = ref => ui.canvas.board.querySelector('[data-card="' + ref + '"]');
const isNarrow = () => ui.canvas.view.clientWidth < 700;
const isFiltered = () => Boolean(filter.decisions.length || filter.states.length || filter.first || filter.text);

function readAddress() {
  const query = new URLSearchParams(location.search);
  const listed = (name, known) => (query.get(name) ?? '').split(',').filter(value => Object.hasOwn(known, value));
  filter = { decisions: listed('decision', decisions), states: listed('state', states), first: query.has('first'), text: query.get('q') ?? '' };
  selected = find(query.get('at')) ? query.get('at') : null;
}

function writeAddress() {
  const parts = [selected && 'at=' + selected, filter.decisions.length && 'decision=' + filter.decisions, filter.states.length && 'state=' + filter.states,
    filter.first && 'first', filter.text && 'q=' + encodeURIComponent(filter.text)].filter(Boolean);
  history.replaceState(history.state, '', location.pathname + (parts.length ? '?' + parts.join('&') : ''));
}

function mapCard(ref, mechanic, place) {
  const [decision, state] = [decisions[mechanic.decision], states[mechanic.unreal.state]];
  return el('button', { type: 'button', class: 'map-card map-' + mechanic.decision, 'data-card': ref, 'aria-pressed': 'false', tabindex: '-1',
    'aria-label': mechanic.name + ', ' + decision.label + ', ' + lowerFirst(state.label),
    style: `left:${place.x}px;top:${place.y}px;width:${card.width}px;height:${card.height}px`, click: () => select(ref) },
  el('small', {}, mechanic.group ?? ''), el('strong', {}, mechanic.name),
  el('span', { class: 'map-foot' }, el('span', { class: 'map-decision' }, sign(decision.sign), ' ' + decision.label),
    el('span', { class: 'map-state-' + mechanic.unreal.state, title: state.label }, dot(mechanic.unreal.state), ' ' + mechanic.unreal.state)));
}

function draw() {
  const shown = filterMap(map.segments, filter);
  const { canvas } = ui;
  const cards = shown.flatMap(segment => segment.mechanics.map(mechanic => [refOf(segment, mechanic), mechanic]));
  layout = shown.length ? layoutMap(shown, { width: canvas.view.clientWidth, height: canvas.view.clientHeight })
    : { size: { width: 1, height: 1 }, boxes: [], places: new Map() };
  const lines = svg('svg', { width: layout.size.width, height: layout.size.height, 'aria-hidden': 'true', class: 'map-lines' });
  const names = new Map(shown.map(segment => [segment.id, segment.name]));
  canvas.board.replaceChildren(
    ...layout.boxes.map(({ id, x, y, width, height }) => el('div', { class: 'map-segment', 'data-segment': id,
      style: `left:${x}px;top:${y}px;width:${width}px;height:${height}px` }, el('h2', { style: `height:${box.title}px` }, names.get(id)))),
    ...cards.map(([ref, mechanic]) => mapCard(ref, mechanic, layout.places.get(ref))), lines);
  if (!layout.places.has(selected)) selected = null;
  focused = selected ?? layout.places.keys().next().value;
  ui.count.textContent = cards.length + ' of ' + plural(everything().length, 'mechanic');
  ui.nothing.hidden = Boolean(cards.length);
  ui.clear.hidden = !isFiltered();
  for (const [node, pressed] of ui.chips) node.setAttribute('aria-pressed', String(pressed()));
  mark();
}

const fit = () => ui.canvas.fit(layout.size, { tall: isNarrow() });

// Lights the chosen card with what it links to, joins them and fades the rest.
function mark() {
  const near = selected ? links(selected) : [];
  const lit = new Set([selected, ...near]);
  const { board } = ui.canvas;
  board.classList.toggle('tree-focus', Boolean(selected));
  for (const node of board.querySelectorAll('.map-card')) {
    node.classList.toggle('tree-lit', lit.has(node.dataset.card));
    node.setAttribute('aria-pressed', String(node.dataset.card === selected));
    node.tabIndex = node.dataset.card === focused ? 0 : -1;
  }
  const from = layout.places.get(selected);
  board.querySelector('.map-lines').replaceChildren(...near.filter(ref => layout.places.has(ref)).map(ref => {
    const to = layout.places.get(ref);
    // From the facing sides: left and right, or top and bottom in the same column.
    const [dx, dy] = [Math.sign(to.x - from.x), Math.sign(to.y - from.y)];
    const [ax, ay] = dx ? [dx, 0] : [0, dy];
    const edge = (place, way) => [place.x + card.width / 2 * (1 + ax * way), place.y + card.height / 2 * (1 + ay * way)];
    const [[x1, y1], [x2, y2]] = [edge(from, 1), edge(to, -1)];
    const bend = Math.hypot(x2 - x1, y2 - y1) / 3;
    return svg('path', { class: 'tree-line tree-lit',
      d: `M${x1} ${y1} C${x1 + ax * bend} ${y1 + ay * bend} ${x2 - ax * bend} ${y2 - ay * bend} ${x2} ${y2}` });
  }));
}

function select(ref) {
  selected = ref;
  if (ref && !layout.places.has(ref)) {
    setFilter({ decisions: [], states: [], first: false, text: '' });
    return select(ref);
  }
  if (ref) focused = ref;
  writeAddress();
  mark();
  drawDetails();
  if (!ref) return undefined;
  ui.canvas.reveal(cardNode(ref));
  // On a phone the rules are under the canvas.
  if (isNarrow()) ui.details.scrollIntoView({ block: 'start' });
  return undefined;
}

function setFilter(change) {
  filter = { ...filter, ...change };
  if (ui.search.value !== filter.text) ui.search.value = filter.text;
  draw();
  drawDetails();
  writeAddress();
  fit();
}

const answer = (question, text) => el('p', {}, el('strong', {}, question + ': '), text);

function rule(title, text, notes, answers = []) {
  return el('section', { 'aria-label': title }, el('h3', {}, title), answers, text ? el('p', { class: 'map-rule' }, text) : null,
    notes.filter(Boolean).map(note => el('p', { class: 'muted' }, note)));
}

// Where the Hub shows the values, when it has a page for them.
function valuesLink(values) {
  const path = String(values).replace(/^balance\/units\//, 'edit/$&');
  return /^(?:mechanics|attributes|edit\/balance\/units)\/[a-z0-9-]+$/.test(path) ? link(values, '/' + path) : el('code', {}, 'content/' + values);
}

function drawDetails() {
  const entry = selected && find(selected);
  ui.details.hidden = !entry;
  if (!entry) return;
  const { ref, segment, mechanic } = entry;
  const { wbc2, ours, question, unreal } = mechanic;
  const decision = decisions[mechanic.decision];
  const near = links(ref);
  const known = new Set(everything().map(other => other.ref));
  const lost = mechanic.links.filter(other => !known.has(other));
  ui.details.replaceChildren(...[
    el('div', { class: 'section-heading' }, el('h2', {}, mechanic.name),
      button('Close', () => { select(null); cardNode(focused)?.focus({ preventScroll: true }); }, { class: 'quiet' })),
    el('p', { class: 'map-badges' }, el('span', { class: 'status-badge map-badge map-' + mechanic.decision }, sign(decision.sign), ' ' + decision.label),
      ' ', el('span', { class: 'status-badge map-badge' }, dot(unreal.state), ' ' + states[unreal.state].label),
      mechanic.firstPlayable === true ? [' ', el('span', { class: 'status-badge map-badge' }, 'First match')] : null),
    el('p', { class: 'muted' }, [segment.name, mechanic.group, 'from ' + (origins[mechanic.origin] ?? 'an unknown origin')].filter(Boolean).join(' · ')),
    question ? el('section', { class: 'map-question', 'aria-label': 'Open question' }, el('h3', {}, 'Open question'), el('p', {}, question.text),
      question.recommendation ? el('p', {}, el('strong', {}, 'Recommended: '), question.recommendation) : null) : null,
    el('div', { class: 'map-rules' },
      rule('WBC2 reference', wbc2?.rule ?? 'WBC2 has nothing like it.', wbc2 ? [wbc2.source && 'Source: ' + wbc2.source, certainties[wbc2.certainty]] : []),
      rule('Warlords (new)', ours?.rule, [ours?.decided && 'Decided: ' + ours.decided],
        [answer('In our game', decision.inGame), answer('In Unreal', [states[unreal.state].built, unreal.note].filter(Boolean).join(' '))])),
    mechanic.values ? el('p', {}, el('strong', {}, 'Values: '), valuesLink(mechanic.values)) : null,
    near.length || lost.length ? el('div', { class: 'tree-relatives' }, el('strong', {}, 'Linked: '), near.map(other => {
      const { segment: theirs, mechanic: linked } = find(other);
      return button(theirs.name + ' · ' + linked.name, () => select(other), { class: 'quiet' });
    }), lost.map(other => el('span', { class: 'muted' }, other + (map.missing.includes(other.split('/')[0]) ? ' (not written yet)' : ' (not found)')))) : null,
    button('Show on the map', () => {
      ui.canvas.centre(cardNode(ref), Math.max(ui.canvas.camera.scale, 0.8));
      if (isNarrow()) ui.canvas.view.scrollIntoView({ block: 'center' });
    }, { class: 'quiet' }),
  ].filter(Boolean));
  ui.details.scrollTop = 0;
}

function showSegment(id) {
  if (!layout.boxes.some(entry => entry.id === id)) setFilter({ decisions: [], states: [], first: false, text: '' });
  const place = layout.boxes.find(entry => entry.id === id);
  const { view } = ui.canvas;
  const scale = Math.min(1, (view.clientWidth - 12) / place.width, isNarrow() ? 1 : Math.max(0.7, (view.clientHeight - 24) / place.height));
  ui.canvas.moveTo({ scale, x: Math.max(6, (view.clientWidth - place.width * scale) / 2) - place.x * scale, y: 6 - place.y * scale });
}

function segmentButton(segment) {
  const { total, done, partial, none, open } = countStates(segment.mechanics);
  const part = (state, count) => el('i', { class: 'map-bar-' + state, style: 'flex-grow:' + count });
  return button([el('strong', {}, segment.name), ' ', open ? el('span', { class: 'map-open' }, sign('?'), ' ' + open + ' open') : '',
    el('span', { class: 'map-bar', 'aria-hidden': 'true' }, total ? [part('done', done), part('partial', partial), part('none', none)] : null),
    ' ', el('small', {}, `${done} done · ${partial} partial · ${none} none`)], () => showSegment(segment.id), { class: 'map-jump', title: segment.summary });
}

// A pressed chip shows its kind; more chips of one kind add to it.
function chip(kind, value, { sign: mark, label }, count) {
  const node = button([mark ? sign(mark) : dot(value), ' ' + label + ' ', el('b', {}, String(count))], () =>
    setFilter({ [kind]: filter[kind].includes(value) ? filter[kind].filter(entry => entry !== value) : [...filter[kind], value] }),
  { class: 'map-chip' + (kind === 'decisions' ? ' map-' + value : '') });
  ui.chips.push([node, () => filter[kind].includes(value)]);
  return node;
}

function problemList() {
  if (!map.problems.length) return null;
  return el('div', { class: 'panel map-problems', role: 'alert' }, el('strong', { class: 'field-error' }, plural(map.problems.length, 'problem') + ' in the files'),
    el('ul', {}, map.problems.map(({ path, message }) => el('li', {}, message + ' ', el('code', {}, path)))));
}

function listen() {
  const { board, view } = ui.canvas;
  board.addEventListener('keydown', event => {
    if (!event.key.startsWith('Arrow') || !event.target.matches('.map-card')) return;
    event.preventDefault();
    focused = neighbour(layout.places, event.target.dataset.card, event.key);
    for (const node of board.querySelectorAll('.map-card')) node.tabIndex = node.dataset.card === focused ? 0 : -1;
    cardNode(focused).focus({ preventScroll: true });
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || !selected || event.target.matches('input') || document.querySelector('dialog[open]')) return;
    select(null);
  });
  // A turned phone gets the other layout; its address bar only changes the height.
  let width = view.clientWidth;
  window.addEventListener('resize', () => {
    if (view.clientWidth === width) return;
    width = view.clientWidth;
    draw();
    fit();
  });
}

export default async function render() {
  map = await api('/api/mechanics-map');
  links = linksOf(map.segments);
  heading('Mechanics map');
  const mechanics = everything().map(entry => entry.mechanic);
  if (!mechanics.length) {
    main.append(...[problemList(), empty('No segment is written yet.')].filter(Boolean));
    return;
  }
  readAddress();
  const board = createCanvas('Mechanics map', {
    onZoom: scale => {
      board.board.style.setProperty('--scale', scale);
      board.board.classList.toggle('map-far', scale < farScale);
    },
    // Beside the canvas on a wide screen, the details lie over its right side.
    covered: () => ui.details.hidden || isNarrow() ? 0 : ui.details.offsetWidth,
  });
  ui = {
    canvas: board, chips: [],
    details: el('aside', { class: 'panel map-details', 'aria-label': 'Chosen mechanic', hidden: '' }),
    count: el('span', { role: 'status', class: 'muted' }),
    nothing: el('p', { class: 'empty map-nothing', hidden: '' }, 'No mechanic matches.'),
    search: el('input', { type: 'search', 'aria-label': 'Search mechanics', placeholder: 'Search mechanics', input: () => setFilter({ text: ui.search.value }) }),
    clear: button('Show all', () => setFilter({ decisions: [], states: [], first: false, text: '' }), { class: 'quiet', hidden: '' }),
  };
  ui.search.value = filter.text;
  const counted = (known, valueOf) => Object.entries(known).map(([value, look]) => [value, look, mechanics.filter(mechanic => valueOf(mechanic) === value).length]);
  const first = button(['First match ', el('b', {}, String(mechanics.filter(mechanic => mechanic.firstPlayable === true).length))],
    () => setFilter({ first: !filter.first }), { class: 'map-chip', title: 'Needed for the first match, Dwarves against Dwarves' });
  ui.chips.push([first, () => filter.first]);
  main.append(...[problemList(),
    el('nav', { class: 'map-jumps', 'aria-label': 'Segments' }, map.segments.map(segmentButton),
      map.missing.length ? el('p', { class: 'muted' }, 'Not written yet: ' + map.missing.join(', ')) : null),
    el('div', { class: 'map-bars' }, el('div', { class: 'map-filters', role: 'group', 'aria-label': 'Filters' },
      el('div', {}, counted(decisions, mechanic => mechanic.decision).map(([value, look, count]) => chip('decisions', value, look, count))),
      el('div', {}, counted(states, mechanic => mechanic.unreal.state).map(([value, look, count]) => chip('states', value, look, count)), first)),
      el('div', { class: 'map-tools' }, ui.search, ui.count, ui.clear,
      button('Fit', fit, { class: 'quiet' }), button('−', () => board.zoom(1 / 1.25), { class: 'quiet', 'aria-label': 'Zoom out' }),
      button('+', () => board.zoom(1.25), { class: 'quiet', 'aria-label': 'Zoom in' }))),
    el('div', { class: 'map-wrap' }, board.view, ui.nothing, ui.details)].filter(Boolean));
  const wanted = selected;
  draw();
  if (wanted && !selected) {
    // The address names a card that its own filter hides: the card wins.
    filter = { decisions: [], states: [], first: false, text: '' };
    ui.search.value = '';
    selected = wanted;
    draw();
  }
  listen();
  fit();
  drawDetails();
  const segment = new URLSearchParams(location.search).get('in');
  if (selected) board.centre(cardNode(selected), Math.max(board.camera.scale, 0.8));
  else if (layout.boxes.some(entry => entry.id === segment)) showSegment(segment);
}
