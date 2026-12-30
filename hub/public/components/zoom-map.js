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

// `castles` is a picture for each capital, `banner(province)` the picture of the banner planted there or null, `open(province)`
// says if it can be attacked and glitters, `chosen()` is the province under the turning `sword`, all as in WBC2.
// `menu` is a node shown in the corner of the map.
// `fill(province)` gives [r, g, b, opacity from 0 to 1] or null, `choose(province)` is called on a click.
export function zoomMap({ picture, map, alt, provinces, fill, choose, castles = new Map(), banner = () => null, open = () => false, chosen = () => null, sword = null, menu = null }) {
  const { width, height } = map;
  const byNumber = new Map(provinces.map(item => [item.number, item]));
  const byId = new Map(provinces.map(item => [item.id, item]));
  const view = { x: 0, y: 0, scale: 1 };
  const shapes = new Map(provinces.map(item => [item, svg('path', { d: map.shapes[item.number], class: 'province' }, svg('title', {}, document.createTextNode(item.name)))]));
  const realm = ([a, b]) => !byNumber.has(b) || !byNumber.has(a) ? ' coast' : byNumber.get(a).race === byNumber.get(b).race ? '' : ' realm';
  const lines = map.borders.map(line => svg('path', { d: line[2], class: 'border' + realm(line) }));
  const names = new Map(provinces.map(item => [item, svg('text', { class: item.capital ? 'capital' : '' }, (item.capital && !castles.has(item) ? '★ ' : '') + item.name)]));
  const ground = svg('image', { href: picture, width, height, class: 'ground' });
  const keeps = new Map([...castles].sort(([a], [b]) => a.at[1] - b.at[1]).map(([item, href]) =>
    [item, svg('image', { href, class: 'castle', preserveAspectRatio: 'xMidYMax meet', 'aria-hidden': 'true' })]));
  const banners = new Map();
  const stars = new Map();
  const [bannerLayer, starLayer] = [svg('g', { 'aria-hidden': 'true' }), svg('g', { 'aria-hidden': 'true' })];
  const blade = svg('g', { class: 'sword', 'aria-hidden': 'true' }, svg('ellipse', { rx: 0.16, ry: 0.05 }),
    svg('g', {}, svg('image', { ...(sword && { href: sword }), x: -0.5, y: -1.08, width: 1, height: 1 })));
  const node = svg('svg', { class: 'etheria-overlay', role: 'group', 'aria-label': alt + '. Plus and minus zoom, arrows move, 0 shows the whole map.', tabindex: 0 },
    ground, svg('g', {}, ...shapes.values()),
    svg('path', { d: map.borders.map(line => line[2]).join(''), class: 'casing' }), svg('g', { 'aria-hidden': 'true' }, ...lines),
    starLayer, svg('g', {}, ...keeps.values()), bannerLayer, svg('g', { class: 'names', 'aria-hidden': 'true' }, ...names.values()), blade);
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
    stand();
  }

  // Castles and banners grow slower than the map, so that near there is room round them, and stay readable on a phone.
  const pixels = () => node.clientWidth ? width / view.scale / node.clientWidth : 0;
  const tall = () => Math.max(height * 0.078 / Math.sqrt(view.scale), 26 * pixels());
  const bannerTall = () => Math.max(height * 0.054 / Math.sqrt(view.scale), 16 * pixels());
  const foot = item => [item.at[0] * width, item.at[1] * height];
  const bannerFoot = item => keeps.has(item) ? [foot(item)[0] + tall() * 0.6, foot(item)[1] + tall() * 0.05] : foot(item);
  function put(image, [x, y], size) {
    for (const [key, value] of Object.entries({ x: x - size / 2, y: y - size, width: size, height: size })) image.setAttribute(key, value.toFixed(2));
  }
  function stand() {
    for (const [item, image] of keeps) put(image, foot(item), tall() * 1.15);
    for (const [item, image] of banners) put(image, bannerFoot(item), bannerTall());
    const size = Math.max(height * 0.0075 / Math.sqrt(view.scale), 4 * pixels());
    for (const layer of stars.values()) for (const star of layer.children) star.setAttribute('transform', `translate(${star.dataset.at}) scale(${size.toFixed(3)})`);
    const under = chosen();
    blade.style.display = under && sword ? '' : 'none';
    if (under) blade.setAttribute('transform', `translate(${foot(under).join(' ')}) scale(${(tall() * 1.15).toFixed(2)})`);
  }

  // Stars all over a province, none in step with the one beside it.
  function glitter(item) {
    const layer = svg('g', { class: 'stars', 'data-province': item.id });
    const box = shapes.get(item).getBBox();
    const gap = Math.max(20, Math.sqrt(box.width * box.height) / 4.5);
    const spots = [];
    for (let row = 0; row * gap <= box.height; row++)
      for (let column = 0; column * gap <= box.width; column++) {
        const shift = Math.sin((row * 7 + column * 13 + item.number) * 12.9898) * 0.3;
        spots.push([box.x + (column + 0.5 * (row % 2) + 0.25 + shift) * gap, box.y + (row + 0.5 - shift) * gap]);
      }
    const inside = spots.filter(([x, y]) => shapes.get(item).isPointInFill(new DOMPoint(x, y)));
    for (const [i, [x, y]] of (inside.length ? inside : [foot(item)]).entries()) {
      const star = svg('g', { 'data-at': `${x.toFixed(1)} ${y.toFixed(1)}` }, svg('g', { class: 'star' },
        svg('circle', { r: 0.75 }), svg('path', { d: 'M0-1.7Q.12-.12 1.7 0Q.12.12 0 1.7Q-.12.12-1.7 0Q-.12-.12 0-1.7' })));
      star.firstChild.style.animationDelay = `${-((i * 0.77 + item.number * 0.31) % 2.4).toFixed(2)}s`;
      layer.append(star);
    }
    return layer;
  }

  // Names keep their size on the screen; one that is wider than its province, or lies on a name that
  // matters more (capitals, then large provinces), waits until the map is nearer.
  function label() {
    if (!node.clientWidth) return;                                        // not on the page yet: nothing can be measured
    const pixel = width / view.scale / node.clientWidth;
    const size = 12.5 * pixel;
    const taken = [];
    const busy = new Set([...keeps.keys(), ...banners.keys()]);
    const figures = [...[...keeps.keys()].map(item => [foot(item), tall() * 1.15]), ...[...banners.keys()].map(item => [bannerFoot(item), bannerTall()])]
      .map(([[x, y], high]) => ({ x, half: high * 0.35, top: y - high, bottom: y }));
    const down = item => item.at[1] * height + (busy.has(item) ? size * 0.75 : 0);      // under the castle or the troop
    for (const item of ranked) {
      const name = names.get(item);
      if (!wide.has(item)) wide.set(item, shapes.get(item).getBBox().width);
      name.setAttribute('x', item.at[0] * width);
      name.setAttribute('y', down(item));
      name.setAttribute('font-size', size.toFixed(3));
      const [x, y, half] = [item.at[0] * width, down(item), (item.name.length + (item.capital ? 2 : 0)) * size * 0.29];
      const behind = !item.capital && figures.some(other => Math.abs(other.x - x) < other.half + half && y > other.top - size / 2 && y < other.bottom + size / 2);
      const free = !behind && !taken.some(other => Math.abs(other.x - x) < other.half + half && Math.abs(other.y - y) < size * 1.15);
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

  let painted = false;                                                     // a banner is seen being planted, except the first ones
  function paint() {
    for (const [item, shape] of shapes) {
      const colour = fill(item);
      shape.setAttribute('fill', colour ? `rgb(${colour.slice(0, 3).join(' ')} / ${colour[3]})` : 'transparent');
      shape.classList.toggle('open', open(item));
      const planted = banner(item);
      if (!planted) { banners.get(item)?.remove(); banners.delete(item); }
      else if (banners.get(item)?.getAttribute('href') !== planted) {
        banners.get(item)?.remove();
        banners.set(item, svg('image', { href: planted, class: painted ? 'banner planted' : 'banner', 'data-province': item.id, preserveAspectRatio: 'xMidYMax meet' }));
      }
      if (!open(item)) { stars.get(item)?.remove(); stars.delete(item); }
      else if (!stars.has(item) && node.isConnected) {
        stars.set(item, glitter(item));
        starLayer.append(stars.get(item));
      }
    }
    painted = node.isConnected;
    // Those nearer to the front stand over those behind them.
    for (const [item, image] of banners) if (!image.parentNode)
      bannerLayer.insertBefore(image, [...bannerLayer.children].find(other => byId.get(other.dataset.province).at[1] > item.at[1]) ?? null);
    stand();
    label();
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

  new ResizeObserver(paint).observe(node);
  show(0, 0, 1);
  paint();
  return { node: el('div', { class: 'etheria-map etheria-zoom' }, node, menu, el('div', { class: 'etheria-buttons' }, nearer, farther, whole, shown)), paint, reveal,
    look(href) { ground.setAttribute('href', href); } };
}
