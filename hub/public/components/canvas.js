// A board to drag and zoom inside a frame (T148, T251). Pages put absolutely
// placed `[data-card]` nodes on `board`; mouse, wheel, fingers and Tab move it.
import { el } from '../dom.js';

const zoomLimits = [0.12, 1.6];
const clampScale = scale => Math.min(zoomLimits[1], Math.max(zoomLimits[0], scale));

// `covered` gives the pixels at the right of the frame that something hides.
export function createCanvas(label, { onZoom = () => {}, covered = () => 0 } = {}) {
  const board = el('div', { class: 'tree-board' });
  const view = el('div', { class: 'tree-view', role: 'group', 'aria-label': label }, board);
  let camera = { x: 0, y: 0, scale: 1 };

  function moveTo(next) {
    const zoomed = next.scale !== camera.scale;
    camera = next;
    board.style.transform = `translate(${camera.x}px, ${camera.y}px) scale(${camera.scale})`;
    if (zoomed) onZoom(camera.scale);
  }

  function zoom(factor, point = { x: view.clientWidth / 2, y: view.clientHeight / 2 }) {
    const scale = clampScale(camera.scale * factor);
    const ratio = scale / camera.scale;
    moveTo({ scale, x: point.x - (point.x - camera.x) * ratio, y: point.y - (point.y - camera.y) * ratio });
  }

  // All of `size` in the frame, or with `tall` its whole width from the top.
  function fit(size, { tall = false } = {}) {
    const { clientWidth, clientHeight } = view;
    const margin = tall ? 12 : 32;
    const wide = (clientWidth - margin) / size.width;
    const scale = clampScale(Math.min(1, wide, tall ? 1 : (clientHeight - margin) / size.height));
    moveTo({ scale, x: (clientWidth - size.width * scale) / 2, y: tall ? margin / 2 : (clientHeight - size.height * scale) / 2 });
  }

  function centre(node, scale = camera.scale) {
    moveTo({ scale, x: (view.clientWidth - covered()) / 2 - (node.offsetLeft + node.offsetWidth / 2) * scale,
      y: view.clientHeight / 2 - (node.offsetTop + node.offsetHeight / 2) * scale });
  }

  // Centres a card that is not wholly in sight.
  function reveal(node) {
    const [box, frame] = [node.getBoundingClientRect(), view.getBoundingClientRect()];
    if (box.left < frame.left || box.right > frame.right - covered() || box.top < frame.top || box.bottom > frame.bottom) centre(node);
  }

  const fingers = new Map(); // pointer id -> where it is, in the page
  let start = null; // where one finger or the mouse went down
  let moved = false;
  const middle = () => {
    const [a, b] = [...fingers.values()];
    const box = view.getBoundingClientRect();
    return { x: (a.x + b.x) / 2 - box.x, y: (a.y + b.y) / 2 - box.y, apart: Math.max(1, Math.hypot(a.x - b.x, a.y - b.y)) };
  };
  view.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
    if (!fingers.size) moved = false;
    if (fingers.size === 2) return;
    fingers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    start = { x: event.clientX, y: event.clientY };
  });
  view.addEventListener('pointermove', event => {
    const last = fingers.get(event.pointerId);
    if (!last) return;
    const now = { x: event.clientX, y: event.clientY };
    if (fingers.size === 2) {
      const before = middle();
      fingers.set(event.pointerId, now);
      const after = middle();
      moved = true;
      moveTo({ ...camera, x: camera.x + after.x - before.x, y: camera.y + after.y - before.y });
      zoom(after.apart / before.apart, after);
      return;
    }
    if (!moved && Math.hypot(now.x - start.x, now.y - start.y) < 5) return;
    if (!moved) view.setPointerCapture(event.pointerId);
    moved = true;
    fingers.set(event.pointerId, now);
    moveTo({ ...camera, x: camera.x + now.x - last.x, y: camera.y + now.y - last.y });
  });
  for (const name of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    view.addEventListener(name, event => { fingers.delete(event.pointerId); });
  }
  // A mouse released outside before a drag began is not seen by the frame.
  view.addEventListener('pointerleave', event => { if (!moved) fingers.delete(event.pointerId); });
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
  // The keyboard reaches cards outside the view: bring them in instead of scrolling the frame.
  view.addEventListener('focusin', event => {
    view.scrollTo(0, 0);
    const node = event.target.closest('[data-card]');
    if (node && event.target.matches(':focus-visible')) reveal(node);
  });

  return { view, board, moveTo, zoom, fit, centre, reveal, get camera() { return camera; } };
}

export function svg(tag, attrs) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  return node;
}
