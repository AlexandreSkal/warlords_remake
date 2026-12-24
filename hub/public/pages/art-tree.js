// The genealogy canvas: which version came from which, for one unit (T148).
import { slotName, versionName } from '../art-compare.js';
import { button, el, empty, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { buildTree, layoutTree, lineage, refOf } from '../art-tree.js';
import {
  approve, artUrl, confirmTrash, deleteArt, loadArt, pictureAttrs, refName, requestForm, requestVersion, treeUrl, versionMedia, videoAttrs,
} from '../art-data.js';
import { detailsButton, openRequests, versionSummary } from '../components/art-details.js';

const card = { width: 184, height: 196, gapX: 76, gapY: 26 };
const zoomLimits = [0.12, 1.6];
const stateLabels = {
  approved: 'Approved', used: 'Used', review: 'In review', failed: 'Failed its own check', old: 'Replaced',
};

let art;
let tree;
let all = false;
let open;
let selected; // ref of the chosen version, or null
let camera; // { x, y, scale } of the board inside the view
let size; // board size in pixels at scale 1
let ui;

function thumbnail({ key, stage, version }) {
  const file = kind => version.files.find(entry => entry.kind === kind);
  const image = file('image');
  const video = file('video');
  if (video && (stage === 'animation' || !image)) {
    // The first frame is enough here; the details play it.
    const node = el('video', { ...videoAttrs(art, key, version.id, video.name), playsinline: '', tabindex: '-1', 'aria-hidden': 'true' });
    node.muted = true;
    return node;
  }
  return image ? el('img', { ...pictureAttrs(art, key, version.id, image.name, '160px'), alt: '', draggable: 'false' })
    : el('span', { class: 'tree-file' }, file('model') ? '3D model' : version.files.map(entry => entry.name.split('.').pop()).join(', ') || 'No files');
}

function treeCard(node, place) {
  const title = slotName(node.key, node.slot) + ' ' + versionName(node.version);
  const choose = el('button', { type: 'button', class: 'tree-choose', 'data-ref': node.ref, 'aria-pressed': 'false',
    'aria-label': node.stage + ' ' + title + ', ' + stateLabels[node.state] + (node.unknown ? ', origin unknown' : ''),
    click: () => select(node.ref) },
  el('span', { class: 'tree-stage' }, node.stage), el('span', { class: 'tree-thumb' }, thumbnail(node)),
  el('strong', {}, title), el('span', { class: 'tree-state' }, stateLabels[node.state] + (node.unknown ? ' · origin unknown' : '')));
  const versions = node.slot.versions.length;
  const last = node.version === node.slot.versions.at(-1);
  const toggle = node.hidden ? button('+' + node.hidden + ' older', () => toggleSlot(node.key),
    { class: 'tree-more', 'aria-label': 'Show all versions of ' + node.key })
    : !all && versions > 1 && last ? button('Close', () => toggleSlot(node.key),
      { class: 'tree-more', 'aria-label': 'Show only the latest version of ' + node.key }) : null;
  return el('div', { class: 'tree-card tree-' + node.state + ' tree-stage-' + node.stage, 'data-card': node.ref,
    style: 'left:' + place.x + 'px;top:' + place.y + 'px' }, choose, toggle);
}

const svg = (tag, attrs) => {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  return node;
};

function drawBoard() {
  tree = buildTree(art, { open, all });
  const layout = layoutTree(tree);
  const at = ref => {
    const { column, row } = layout.places.get(ref);
    return { x: column * (card.width + card.gapX), y: row * (card.height + card.gapY) };
  };
  size = { width: layout.columns * (card.width + card.gapX) - card.gapX, height: layout.rows * (card.height + card.gapY) - card.gapY };
  const lines = svg('svg', { width: Math.max(0, size.width), height: Math.max(0, size.height), 'aria-hidden': 'true' });
  for (const { from, to } of tree.edges) {
    const start = at(from);
    const end = at(to);
    const [x1, y1, x2, y2] = [start.x + card.width, start.y + card.height / 2, end.x, end.y + card.height / 2];
    const bend = Math.max(card.gapX / 2, (x2 - x1) / 3);
    const line = svg('path', { d: `M${x1} ${y1} C${x1 + bend} ${y1} ${x2 - bend} ${y2} ${x2} ${y2}`, class: 'tree-line' });
    line.dataset.from = from;
    line.dataset.to = to;
    lines.append(line);
  }
  // Reading order for the keyboard: left to right, then down.
  const ordered = tree.nodes.map(node => [node, at(node.ref)]).sort(([, a], [, b]) => a.x - b.x || a.y - b.y);
  ui.board.replaceChildren(lines, ...ordered.map(([node, place]) => treeCard(node, place)));
  if (!tree.nodes.some(node => node.ref === selected)) selected = null;
  mark();
}

// Lights the lineage of the chosen card and fades the rest.
function mark() {
  const lit = selected ? lineage(tree, selected) : null;
  ui.board.classList.toggle('tree-focus', Boolean(lit));
  for (const node of ui.board.querySelectorAll('.tree-card')) {
    node.classList.toggle('tree-lit', Boolean(lit?.has(node.dataset.card)));
    node.querySelector('.tree-choose').setAttribute('aria-pressed', String(node.dataset.card === selected));
  }
  for (const line of ui.board.querySelectorAll('.tree-line')) {
    line.classList.toggle('tree-lit', Boolean(lit?.has(line.dataset.from) && lit.has(line.dataset.to)));
  }
}

function select(ref) {
  selected = ref;
  history.replaceState(history.state, '', treeUrl(art, ref));
  mark();
  drawDetails();
}

const cardNode = ref => ui.board.querySelector('[data-card="' + ref + '"]');

// Opens or closes a slot and keeps its card under the pointer.
function toggleSlot(key) {
  const before = [...ui.board.querySelectorAll('.tree-card')].findLast(node => node.dataset.card.startsWith(key + '@')).getBoundingClientRect();
  if (open.has(key)) open.delete(key); else open.add(key);
  drawBoard();
  drawDetails();
  const node = [...ui.board.querySelectorAll('.tree-card')].findLast(entry => entry.dataset.card.startsWith(key + '@'));
  const after = node.getBoundingClientRect();
  moveTo({ ...camera, x: camera.x + before.x - after.x, y: camera.y + before.y - after.y });
  (node.querySelector('.tree-more') ?? node.querySelector('.tree-choose')).focus({ preventScroll: true });
}

function moveTo(next) {
  camera = next;
  ui.board.style.transform = `translate(${camera.x}px, ${camera.y}px) scale(${camera.scale})`;
}

const clampScale = scale => Math.min(zoomLimits[1], Math.max(zoomLimits[0], scale));

function zoom(factor, point = { x: ui.view.clientWidth / 2, y: ui.view.clientHeight / 2 }) {
  const scale = clampScale(camera.scale * factor);
  const ratio = scale / camera.scale;
  moveTo({ scale, x: point.x - (point.x - camera.x) * ratio, y: point.y - (point.y - camera.y) * ratio });
}

function fit() {
  const { clientWidth, clientHeight } = ui.view;
  const scale = clampScale(Math.min(1, (clientWidth - 32) / size.width, (clientHeight - 32) / size.height));
  moveTo({ scale, x: (clientWidth - size.width * scale) / 2, y: (clientHeight - size.height * scale) / 2 });
}

function centre(ref, scale = camera.scale) {
  const node = cardNode(ref);
  if (!node) return;
  moveTo({ scale, x: ui.view.clientWidth / 2 - (node.offsetLeft + card.width / 2) * scale,
    y: ui.view.clientHeight / 2 - (node.offsetTop + card.height / 2) * scale });
}

function listenToView() {
  const { view } = ui;
  let drag = null;
  let moved = false;
  view.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
    moved = false;
    drag = { id: event.pointerId, x: event.clientX - camera.x, y: event.clientY - camera.y, fromX: event.clientX, fromY: event.clientY };
  });
  view.addEventListener('pointermove', event => {
    if (event.pointerId !== drag?.id) return;
    if (!moved && Math.hypot(event.clientX - drag.fromX, event.clientY - drag.fromY) < 5) return;
    if (!moved) view.setPointerCapture(event.pointerId);
    moved = true;
    moveTo({ ...camera, x: event.clientX - drag.x, y: event.clientY - drag.y });
  });
  for (const name of ['pointerup', 'pointercancel']) view.addEventListener(name, () => { drag = null; });
  // The end of a drag is not a choice.
  view.addEventListener('click', event => {
    if (moved) { event.stopPropagation(); event.preventDefault(); }
    moved = false;
  }, true);
  view.addEventListener('wheel', event => {
    event.preventDefault();
    const box = view.getBoundingClientRect();
    zoom(Math.exp(-event.deltaY * (event.deltaMode ? 0.05 : 0.0015)), { x: event.clientX - box.x, y: event.clientY - box.y });
  }, { passive: false });
  // Tab reaches cards outside the view: bring them in instead of scrolling the frame.
  view.addEventListener('focusin', event => {
    view.scrollTo(0, 0);
    const node = event.target.closest('.tree-card');
    if (!node || !event.target.matches(':focus-visible')) return;
    const [box, frame] = [node.getBoundingClientRect(), view.getBoundingClientRect()];
    if (box.left < frame.left || box.right > frame.right || box.top < frame.top || box.bottom > frame.bottom) centre(node.dataset.card);
  });
}

async function act(task, errorBox) {
  try {
    art = await task();
    drawBoard();
    drawDetails();
  } catch (error) {
    errorBox.replaceChildren(el('p', { class: 'field-error', role: 'alert' }, error.message));
  }
}

function relatives(label, refs) {
  return refs.length ? el('p', { class: 'tree-relatives' }, label + ': ', refs.map(ref =>
    button(refName(art, ref), () => { select(ref); centre(ref); }, { class: 'quiet' }))) : null;
}

function drawDetails() {
  const node = tree.nodes.find(entry => entry.ref === selected);
  if (!node) {
    ui.details.replaceChildren(empty('Choose a card to see it, where it came from and what was made from it.'));
    return;
  }
  const { key, version, slot, state } = node;
  const errorBox = el('div');
  const request = requestForm(key, note => act(() => requestVersion(art, key, note, version.id), errorBox));
  const canApprove = state !== 'approved' && state !== 'failed';
  // el() drops the parts that do not apply; replaceChildren would print them.
  ui.details.replaceChildren(el('div', {},
    el('div', { class: 'section-heading' }, el('h2', {}, key + ' ' + versionName(version)),
      el('span', { class: 'status-badge tree-badge-' + state }, stateLabels[state])),
    versionMedia(art, key, version, node.name + ' ' + versionName(version)), versionSummary(version),
    relatives('Made from', tree.edges.filter(edge => edge.to === node.ref).map(edge => edge.from))
      ?? el('p', { class: 'tree-relatives' }, node.unknown ? 'Origin unknown: nothing was recorded.' : 'Starts here.'),
    relatives('Used in', tree.edges.filter(edge => edge.from === node.ref).map(edge => edge.to)),
    openRequests(key, slot),
    el('div', { class: 'actions' },
      canApprove ? button('Approve ' + versionName(version), () => act(() => approve(art, key, version.id), errorBox)) : null,
      detailsButton(art, key, slot, version),
      button('Request new version', () => {
        request.hidden = !request.hidden;
        if (!request.hidden) request.querySelector('textarea').focus();
      }, { class: 'quiet' }),
      button('Delete ' + versionName(version), () => {
        if (confirmTrash('Delete ' + key + ' ' + versionName(version) + '?')) void act(() => deleteArt(art, key, version.id), errorBox);
      }, { class: 'quiet danger' })),
    request, errorBox));
}

export default async function render({ race, unit }) {
  art = await loadArt(race, unit);
  if (!art) return missing('Art pipeline', '/production/art');
  heading(art.name + ' · Genealogy');
  all = false;
  open = new Set();
  selected = null;
  const wanted = new URLSearchParams(location.search).get('at');
  const [key, id] = (wanted ?? '').split('@');
  if (art.slots[key]?.versions.some(version => version.id === id)) {
    open.add(key);
    selected = refOf(key, id);
  }
  const everything = el('input', { type: 'checkbox', id: 'tree-all', change: () => {
    all = everything.checked;
    drawBoard();
    drawDetails();
    fit();
  } });
  ui = {
    board: el('div', { class: 'tree-board' }),
    details: el('aside', { class: 'panel tree-details', 'aria-label': 'Chosen version' }),
  };
  ui.view = el('div', { class: 'tree-view', role: 'group', 'aria-label': 'Genealogy' }, ui.board);
  const empties = !Object.values(art.slots).some(slot => slot.versions.length);
  main.append(
    el('p', { class: 'actions' }, link('Back to ' + art.name + ' art', artUrl(art.race, art.unit))),
    ...(empties ? [empty('No art yet.')] : [
      el('div', { class: 'actions tree-tools' },
        button('Fit', fit, { class: 'quiet' }), button('−', () => zoom(1 / 1.25), { class: 'quiet', 'aria-label': 'Zoom out' }),
        button('+', () => zoom(1.25), { class: 'quiet', 'aria-label': 'Zoom in' }),
        el('span', { class: 'art-check' }, everything, el('label', { for: 'tree-all' }, 'Show all versions')),
        el('ul', { class: 'tree-legend', 'aria-label': 'Card colours' }, Object.entries(stateLabels)
          .map(([state, label]) => el('li', { class: 'tree-badge-' + state }, label)))),
      el('div', { class: 'tree-wrap' }, ui.view, ui.details)]));
  if (empties) return undefined;
  listenToView();
  drawBoard();
  drawDetails();
  fit();
  if (selected) centre(selected, Math.max(camera.scale, 0.8));
  return undefined;
}
