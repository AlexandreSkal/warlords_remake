import { el } from '../dom.js';

// A picture of a campaign map with regions to point at. The red channel of the regions picture is the number of the
// province there (255 is none). Both pictures have the same shape; the regions one may be smaller.
export const raceColors = {
  Humans: [64, 120, 255], Dwarves: [200, 140, 60], Undead: [150, 150, 170], Barbarians: [220, 70, 50],
  Minotaurs: [140, 60, 30], Orcs: [70, 170, 60], 'High Elves': [240, 240, 120], 'Wood Elves': [30, 110, 40],
  'Dark Elves': [130, 60, 170], Fey: [240, 120, 220], 'Dark Dwarves': [60, 60, 60], Daemons: [200, 0, 40],
};
export const raceColor = race => raceColors[race] ?? [128, 128, 128];

export function swatch(race) {
  return el('span', { class: 'etheria-swatch', style: `background: rgb(${raceColor(race).join(' ')})`, 'aria-hidden': 'true' });
}

export function field(label, value) {
  return value === null || value === undefined || value === '' ? null
    : el('div', {}, el('dt', {}, label), el('dd', {}, value));
}

export function image(src) {
  return new Promise((resolve, reject) => {
    const node = new Image();
    node.onload = () => resolve(node);
    node.onerror = () => reject(new Error('Could not load ' + src));
    node.src = src;
  });
}

// `nameOf(number)` gives the name of a province, or nothing when there is none; `fill(number, hovered)` its colour with
// opacity, or null; `choose(number)` is called on a click. Call paint() when what fill() answers changes.
export function provinceMap({ art, regions, alt, nameOf, fill, choose }) {
  const { width, height } = regions;
  const probe = document.createElement('canvas');
  probe.width = width;
  probe.height = height;
  const probeContext = probe.getContext('2d', { willReadFrequently: true });
  probeContext.drawImage(regions, 0, 0);
  const index = probeContext.getImageData(0, 0, width, height).data;
  const canvas = el('canvas', { width, height, class: 'etheria-overlay', 'aria-hidden': 'true' });
  const context = canvas.getContext('2d');
  let hovered = null;

  function paint() {
    const frame = context.createImageData(width, height);
    const colours = new Map();
    for (let o = 0; o < index.length; o += 4) {
      const number = index[o];
      if (number === 255) continue;
      if (!colours.has(number)) colours.set(number, nameOf(number) ? fill(number, number === hovered) : null);
      const colour = colours.get(number);
      if (!colour) continue;
      frame.data[o] = colour[0];
      frame.data[o + 1] = colour[1];
      frame.data[o + 2] = colour[2];
      frame.data[o + 3] = colour[3];
    }
    context.putImageData(frame, 0, 0);
  }

  function at(event) {
    const box = canvas.getBoundingClientRect();
    const x = Math.floor((event.clientX - box.left) * width / box.width);
    const y = Math.floor((event.clientY - box.top) * height / box.height);
    if (x < 0 || y < 0 || x >= width || y >= height) return null;
    const number = index[(y * width + x) * 4];
    return number === 255 || !nameOf(number) ? null : number;
  }

  canvas.addEventListener('pointermove', event => {
    const number = at(event);
    if (number === hovered) return;
    hovered = number;
    canvas.title = number === null ? '' : nameOf(number);
    canvas.style.cursor = number === null ? '' : 'pointer';
    paint();
  });
  canvas.addEventListener('pointerleave', () => { hovered = null; paint(); });
  canvas.addEventListener('click', event => {
    const number = at(event);
    if (number !== null) choose(number);
  });
  const node = el('div', { class: 'etheria-map' }, el('img', { src: art.src, alt, width: art.width, height: art.height }), canvas);
  return { node, paint };
}
