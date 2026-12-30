import { button, el } from '../dom.js';

// A campaign map to look at from near (T636): the picture, the provinces as shapes and each border once, as lines that stay
// sharp, all in one SVG whose viewBox is what is seen. `map` is borders.json of content/world/etheria/.
const most = 8;
const step = 1.5;
const svg = (tag, attrs = {}, ...children) => {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  node.append(...children);
  return node;
};
const clamp = (value, low, high) => Math.min(high, Math.max(low, value));

// `fill(province)` gives [r, g, b, opacity from 0 to 1] or null, `choose(province)` is called on a click.
export function zoomMap({ picture, map, alt, provinces, fill, choose }) {
  const { width, height } = map;
  const byNumber = new Map(provinces.map(item => [item.number, item]));
  const view = { x: 0, y: 0, scale: 1 };
  const shapes = new Map(provinces.map(item => [item, svg('path', { d: map.shapes[item.number], class: 'province' }, svg('title', {}, document.createTextNode(item.name)))]));
  const realm = ([a, b]) => !byNumber.has(b) || !byNumber.has(a) ? ' coast' : byNumber.get(a).race === byNumber.get(b).race ? '' : ' realm';
  const lines = map.borders.map(line => svg('path', { d: line[2], class: 'border' + realm(line) }));
  const names = new Map(provinces.map(item => [item, svg('text', { class: item.capital ? 'capital' : '' }, (item.capital ? '★ ' : '') + item.name)]));
  const node = svg('svg', { class: 'etheria-overlay', role: 'group', 'aria-label': alt + '. Plus and minus zoom, arrows move, 0 shows the whole map.', tabindex: 0 },
    svg('image', { href: picture, width, height }), svg('g', {}, ...shapes.values()),
    svg('path', { d: map.borders.map(line => line[2]).join(''), class: 'casing' }), svg('g', { 'aria-hidden': 'true' }, ...lines),
    svg('g', { class: 'names', 'aria-hidden': 'true' }, ...names.values()));
  const shown = el('span', { class: 'etheria-scale', 'aria-live': 'polite' });
  const nearer = button('+', () => zoom(step), { 'aria-label': 'Zoom in', title: 'Zoom in' });
  const farther = button('−', () => zoom(1 / step), { 'aria-label': 'Zoom out', title: 'Zoom out' });
  const whole = button('Whole map', () => show(0, 0, 1));
  const wide = new Map();
  const ranked = [...provinces].sort((a, b) => b.capital - a.capital || b.size - a.size);

  function show(x, y, scale) {
    view.scale = clamp(scale, 1, most);
    if (view.scale < 1.001) view.scale = 1;
    if (view.scale > most * 0.999) view.scale = most;
    const [w, h] = [width / view.scale, height / view.scale];
    view.x = clamp(x, 0, width - w);
    view.y = clamp(y, 0, height - h);
    node.setAttribute('viewBox', [view.x, view.y, w, h].map(part => Number(part.toFixed(3))).join(' '));
    node.style.touchAction = view.scale === 1 ? 'pan-y' : 'none';
    node.classList.toggle('near', view.scale > 1);
    shown.textContent = Math.round(view.scale * 100) + ' %';
    nearer.disabled = view.scale === most;
    farther.disabled = whole.disabled = view.scale === 1;
    label();
  }

  // Names keep their size on the screen; one that is wider than its province, or lies on a name that
  // matters more (capitals, then large provinces), waits until the map is nearer.
  function label() {
    if (!node.clientWidth) return;                                        // not on the page yet: nothing can be measured
    const pixel = width / view.scale / node.clientWidth;
    const size = 12.5 * pixel;
    const taken = [];
    for (const item of ranked) {
      const name = names.get(item);
      if (!wide.has(item)) wide.set(item, shapes.get(item).getBBox().width);
      name.setAttribute('x', item.at[0] * width);
      name.setAttribute('y', item.at[1] * height);
      name.setAttribute('font-size', size.toFixed(3));
      const [x, y, half] = [item.at[0] * width, item.at[1] * height, (item.name.length + (item.capital ? 2 : 0)) * size * 0.29];
      const free = !taken.some(other => Math.abs(other.x - x) < other.half + half && Math.abs(other.y - y) < size * 1.15);
      const fits = free && (item.capital || wide.get(item) > half * 1.7);
      if (fits) taken.push({ x, y, half });
      name.style.display = fits ? '' : 'none';
    }
  }

  // Zoom round a point given as shares of what is seen; the middle when there is none.
  function zoom(times, across = 0.5, down = 0.5) {
    const scale = clamp(view.scale * times, 1, most);
    const grown = 1 / view.scale - 1 / scale;
    show(view.x + width * across * grown, view.y + height * down * grown, scale);
  }

  function reveal(item) {
    const [x, y] = [item.at[0] * width, item.at[1] * height];
    const [w, h] = [width / view.scale, height / view.scale];
    if (x < view.x + w * 0.1 || x > view.x + w * 0.9 || y < view.y + h * 0.1 || y > view.y + h * 0.9) show(x - w / 2, y - h / 2, view.scale);
  }

  function paint() {
    for (const [item, shape] of shapes) {
      const colour = fill(item);
      shape.setAttribute('fill', colour ? `rgb(${colour.slice(0, 3).join(' ')} / ${colour[3]})` : 'transparent');
    }
  }

  const place = event => {
    const box = node.getBoundingClientRect();
    return [(event.clientX - box.left) / box.width, (event.clientY - box.top) / box.height];
  };
  node.addEventListener('wheel', event => {
    if (view.scale === 1 && event.deltaY > 0) return;                     // the whole map is seen: the page scrolls
    event.preventDefault();
    const pixels = event.deltaY * (event.deltaMode === 1 ? 33 : 1);
    zoom(Math.exp(-clamp(pixels, -500, 500) * 0.0016), ...place(event));
  }, { passive: false });

  const fingers = new Map();
  let moved = false;
  node.addEventListener('pointerdown', event => {
    if (event.button) return;
    if (!fingers.size) moved = false;
    fingers.set(event.pointerId, { at: place(event), x: event.clientX, y: event.clientY });
  });
  node.addEventListener('pointermove', event => {
    const finger = fingers.get(event.pointerId);
    if (!finger) return;
    if (!moved && Math.hypot(event.clientX - finger.x, event.clientY - finger.y) < 5) return;
    if (!moved) node.setPointerCapture(event.pointerId);
    moved = true;
    const [was, now] = [finger.at, place(event)];
    finger.at = now;
    const other = [...fingers.values()].find(item => item !== finger);
    if (other) {
      const apart = at => Math.hypot(at[0] - other.at[0], (at[1] - other.at[1]) * height / width);
      zoom(apart(now) / Math.max(apart(was), 0.01), (now[0] + other.at[0]) / 2, (now[1] + other.at[1]) / 2);
    } else show(view.x - (now[0] - was[0]) * width / view.scale, view.y - (now[1] - was[1]) * height / view.scale, view.scale);
  });
  for (const end of ['pointerup', 'pointercancel']) window.addEventListener(end, event => fingers.delete(event.pointerId));
  node.addEventListener('click', event => {
    if (moved) return;
    for (const [item, shape] of shapes) if (shape.contains(event.target)) return choose(item);
  });
  node.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const part = 0.15 / view.scale;
    const moves = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (event.key === '+' || event.key === '=') zoom(step);
    else if (event.key === '-') zoom(1 / step);
    else if (event.key === '0') show(0, 0, 1);
    else if (moves[event.key] && view.scale > 1) show(view.x + moves[event.key][0] * width * part, view.y + moves[event.key][1] * height * part, view.scale);
    else return;
    event.preventDefault();
  });

  new ResizeObserver(label).observe(node);
  show(0, 0, 1);
  paint();
  return { node: el('div', { class: 'etheria-map etheria-zoom' }, node, el('div', { class: 'etheria-buttons' }, nearer, farther, whole, shown)), paint, reveal };
}
