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

// `castles` is a picture for each capital. `army` (optional, armies() of troops.js) gives troops that are dragged or clicked
// from province to province; `figure(troop)` is the picture of one and `march(troop, province)` moves it.
// `state(province)` (optional) is 'yours', 'attack', 'near', 'far' or null: what can be attacked moves, what is far is grey.
// `menu` is a node shown in the corner of the map.
// `fill(province)` gives [r, g, b, opacity from 0 to 1] or null, `choose(province)` is called on a click.
export function zoomMap({ picture, map, alt, provinces, fill, choose, castles = new Map(), army = null, figure, march, state = () => null, menu = null }) {
  const { width, height } = map;
  const byNumber = new Map(provinces.map(item => [item.number, item]));
  const view = { x: 0, y: 0, scale: 1 };
  const shapes = new Map(provinces.map(item => [item, svg('path', { d: map.shapes[item.number], class: 'province' }, svg('title', {}, document.createTextNode(item.name)))]));
  const realm = ([a, b]) => !byNumber.has(b) || !byNumber.has(a) ? ' coast' : byNumber.get(a).race === byNumber.get(b).race ? '' : ' realm';
  const lines = map.borders.map(line => svg('path', { d: line[2], class: 'border' + realm(line) }));
  const names = new Map(provinces.map(item => [item, svg('text', { class: item.capital ? 'capital' : '' }, (item.capital && !castles.has(item) ? '★ ' : '') + item.name)]));
  const ground = svg('image', { href: picture, width, height, class: 'ground' });
  const keeps = new Map([...castles].sort(([a], [b]) => a.at[1] - b.at[1]).map(([item, href]) =>
    [item, svg('image', { href, class: 'castle', preserveAspectRatio: 'xMidYMax meet', 'aria-hidden': 'true' })]));
  const marches = svg('g', { 'aria-hidden': 'true' });
  const pieces = new Map((army?.troops ?? []).map(troop => [troop, svg('g', { class: 'troop', role: 'button', tabindex: 0 },
    svg('image', { href: figure(troop), preserveAspectRatio: 'xMidYMax meet' }))]));
  const pieceLayer = svg('g', {}, ...pieces.values());
  // The same picture without colour, seen only through the shapes of the provinces that are out of reach.
  const id = 'etheria-' + Math.random().toString(36).slice(2);
  const greys = ['near', 'far'].map(kind => ({ kind, hole: svg('path', { fill: '#fff', stroke: '#fff', 'stroke-width': 9, style: 'vector-effect: none' }),      // a little over the drawn coast
    image: svg('image', { href: picture, width, height, class: 'grey ' + kind, mask: `url(#${id}-${kind})`, 'aria-hidden': 'true' }) }));
  const holes = svg('defs', {}, ...greys.map(({ kind, hole }) => svg('mask', { id: `${id}-${kind}` }, hole)));
  const fronts = svg('g', { 'aria-hidden': 'true' });
  const seals = svg('g', { 'aria-hidden': 'true' });
  let held = null;                                                         // the troop picked up
  const node = svg('svg', { class: 'etheria-overlay', role: 'group', 'aria-label': alt + '. Plus and minus zoom, arrows move, 0 shows the whole map.', tabindex: 0 },
    holes, ground, ...greys.map(grey => grey.image), svg('g', {}, ...shapes.values()),
    svg('path', { d: map.borders.map(line => line[2]).join(''), class: 'casing' }), svg('g', { 'aria-hidden': 'true' }, ...lines),
    fronts, marches, svg('g', {}, ...keeps.values()), svg('g', { class: 'names', 'aria-hidden': 'true' }, ...names.values()), pieceLayer, seals);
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

  // Castles and troops grow slower than the map, so that near there is room round them, and stay 26 pixels tall on a phone.
  const pixels = () => node.clientWidth ? width / view.scale / node.clientWidth : 0;
  const tall = () => Math.max(height * 0.078 / Math.sqrt(view.scale), 26 * pixels());
  const foot = item => [item.at[0] * width, item.at[1] * height];
  function put(image, [x, y], size) {
    for (const [key, value] of Object.entries({ x: x - size / 2, y: y - size, width: size, height: size })) image.setAttribute(key, value.toFixed(2));
  }
  function troopFoot(troop) {
    const here = army.troops.filter(other => other.at === troop.at);
    const [x, y] = foot(troop.at);
    const size = tall();
    const spread = (here.indexOf(troop) - (here.length - 1) / 2) * size * 0.55;
    return keeps.has(troop.at) ? [x + size * 0.72 + here.indexOf(troop) * size * 0.55, y + size * 0.12] : [x + spread, y];
  }
  function stand() {
    for (const [item, image] of keeps) put(image, foot(item), tall() * 1.15);
    for (const seal of seals.children) {
      const item = byNumber.get(Number(seal.dataset.province));
      const [x, y] = foot(item);
      const size = Math.max(15 * pixels(), tall() * 0.36);
      seal.setAttribute('transform', `translate(${x} ${keeps.has(item) ? y - tall() * 1.3 : y - size * 0.5}) scale(${size / 24})`);
    }
    if (!army) return;
    for (const [troop, piece] of pieces) {
      put(piece.firstChild, troopFoot(troop), tall());
      piece.setAttribute('aria-label', `Troop of the ${troop.race}, in ${troop.at.name}`);
    }
    marches.replaceChildren(...army.troops.filter(troop => troop.march.length > 1).flatMap(troop => {
      const d = 'M' + troop.march.map(item => foot(item).join(' ')).join('L');
      return [svg('path', { d, class: 'march-under' }), svg('path', { d, class: 'march' })];
    }));
  }
  function hold(troop) {
    held = troop;
    for (const [other, piece] of pieces) piece.classList.toggle('held', other === troop);
    const reach = troop ? army.reach(troop) : [];
    for (const [item, shape] of shapes) shape.classList.toggle('reach', reach.includes(item));
    node.classList.toggle('moving', !!troop);
  }
  function goTo(troop, item) {
    hold(null);
    if (item && army.reach(troop).includes(item)) march(troop, item);
    settle();
  }
  function settle() {
    hold(null);
    paint();
    label();
  }
  const point = event => {
    const [across, down] = place(event);
    return new DOMPoint(view.x + across * width / view.scale, view.y + down * height / view.scale);
  };
  const provinceAt = event => {
    const at = point(event);
    for (const [item, shape] of shapes) if (shape.isPointInFill(at)) return item;
    return null;
  };

  // Names keep their size on the screen; one that is wider than its province, or lies on a name that
  // matters more (capitals, then large provinces), waits until the map is nearer.
  function label() {
    if (!node.clientWidth) return;                                        // not on the page yet: nothing can be measured
    const pixel = width / view.scale / node.clientWidth;
    const size = 12.5 * pixel;
    const taken = [];
    const busy = new Set([...keeps.keys(), ...(army?.troops ?? []).map(troop => troop.at)]);
    const figures = [...[...keeps.keys()].map(item => [foot(item), tall() * 1.15]), ...(army?.troops ?? []).map(troop => [troopFoot(troop), tall()])]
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

  function paint() {
    for (const [item, shape] of shapes) {
      const colour = fill(item);
      shape.setAttribute('fill', colour ? `rgb(${colour.slice(0, 3).join(' ')} / ${colour[3]})` : 'transparent');
      const now = state(item);
      for (const kind of ['yours', 'attack', 'near', 'far'])
        for (const part of [shape, names.get(item), keeps.get(item)]) part?.classList.toggle(kind, now === kind);
    }
    for (const { kind, hole } of greys) hole.setAttribute('d', provinces.filter(item => state(item) === kind).map(item => map.shapes[item.number]).join(''));
    for (const [troop, piece] of pieces) piece.classList.toggle('far', ['near', 'far'].includes(state(troop.at)));
    const targets = provinces.filter(item => state(item) === 'attack');
    fronts.replaceChildren(...targets.map(item => svg('path', { d: map.shapes[item.number], class: 'front' })));
    seals.replaceChildren(...targets.map(item => {
      const seal = svg('g', { class: 'swords' }, svg('g', {}, svg('circle', { r: 11 }),
        svg('path', { d: 'M-6 -6L5 5M6 -6L-5 5', class: 'blade' }), svg('path', { d: 'M1.5 6L6 1.5M-1.5 6L-6 1.5', class: 'hilt' })));
      seal.dataset.province = item.number;
      return seal;
    }));
    stand();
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

  // A troop is dragged, or clicked and then a province is clicked. What starts on a troop never moves the map.
  let justDragged = false;
  for (const [troop, piece] of pieces) {
    let start = null;
    let dragged = false;
    piece.addEventListener('pointerdown', event => {
      if (event.button || start || fingers.size) return;
      event.stopPropagation();
      start = { x: event.clientX, y: event.clientY, id: event.pointerId };
      dragged = false;
      piece.setPointerCapture(event.pointerId);
    });
    piece.addEventListener('pointermove', event => {
      if (event.pointerId !== start?.id) return;
      if (!dragged && Math.hypot(event.clientX - start.x, event.clientY - start.y) < 5) return;
      if (!dragged) {
        hold(troop);
        pieceLayer.prepend(...[...pieces.values()].filter(other => other !== piece));       // on top; moving the piece itself would end the drag
      }
      dragged = true;
      const at = point(event);
      put(piece.firstChild, [at.x, at.y + tall() * 0.12], tall());
      const under = provinceAt(event);
      for (const [item, shape] of shapes) shape.classList.toggle('target', item === under && shape.classList.contains('reach'));
    });
    const drop = event => {
      if (event.pointerId !== start?.id) return;
      start = null;
      for (const shape of shapes.values()) shape.classList.remove('target');
      if (!dragged) return;
      justDragged = true;
      setTimeout(() => { justDragged = false; });                          // the click that ends the drag comes first
      goTo(troop, event.type === 'pointerup' ? provinceAt(event) : null);
    };
    piece.addEventListener('pointerup', drop);
    piece.addEventListener('pointercancel', drop);
    piece.addEventListener('click', event => {
      event.stopPropagation();
      if (justDragged) return;
      if (held && held !== troop && army.reach(held).includes(troop.at)) return goTo(held, troop.at);
      hold(held === troop ? null : troop);
    });
    piece.addEventListener('keydown', event => {
      if (event.key !== 'Enter' && event.key !== ' ') return;
      event.preventDefault();
      hold(held === troop ? null : troop);
    });
  }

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
    if (moved || justDragged) return;
    for (const [item, shape] of shapes) if (shape.contains(event.target)) return held ? goTo(held, item) : choose(item);
  });
  node.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.key === 'Escape' && held) return hold(null);
    const part = 0.15 / view.scale;
    const moves = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (event.key === '+' || event.key === '=') zoom(step);
    else if (event.key === '-') zoom(1 / step);
    else if (event.key === '0') show(0, 0, 1);
    else if (moves[event.key] && view.scale > 1) show(view.x + moves[event.key][0] * width * part, view.y + moves[event.key][1] * height * part, view.scale);
    else return;
    event.preventDefault();
  });

  new ResizeObserver(() => { label(); stand(); }).observe(node);
  show(0, 0, 1);
  settle();
  return { node: el('div', { class: 'etheria-map etheria-zoom' }, node, menu, el('div', { class: 'etheria-buttons' }, nearer, farther, whole, shown)), paint, reveal,
    settle,
    look(href) { for (const image of [ground, ...greys.map(grey => grey.image)]) image.setAttribute('href', href); } };
}
