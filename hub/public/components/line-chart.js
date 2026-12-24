// One line for each side over the time of a match (T279): crosshair, one readout
// for all lines, arrow keys as well as the pointer. The page has the numbers in a table too.
import { el } from '../dom.js';

const ns = 'http://www.w3.org/2000/svg';
const height = 170;
const pad = { top: 10, right: 12, bottom: 24, left: 44 };

function svg(tag, attrs, ...children) {
  const node = document.createElementNS(ns, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  node.append(...children);
  return node;
}

function niceTop(most) {
  const step = 10 ** Math.floor(Math.log10(Math.max(most, 1)));
  return [1, 2, 4, 5, 10].map(part => part * step).find(top => top >= most) ?? most;
}

/** series: [{ name, colour, values }], times in seconds, marks: [{ t, name }] */
export function lineChart({ title, times, series, format = String, clock }) {
  const readout = el('p', { class: 'chart-readout' });
  const frame = el('div', { class: 'chart-frame' });
  const last = times.length - 1;
  let at = last;
  let place = () => {};

  function show(index) {
    at = Math.max(0, Math.min(last, index));
    readout.replaceChildren(el('span', {}, clock(times[at])), ...series.map(({ name, colour, values }) =>
      el('span', { class: 'chart-key' }, el('i', { style: 'background:' + colour, 'aria-hidden': 'true' }), el('strong', {}, format(values[at])), ' ' + name)));
    place();
  }

  function draw() {
    const width = Math.max(240, frame.clientWidth);
    const top = niceTop(Math.max(...series.flatMap(({ values }) => values)));
    const end = times[last] || 1;
    const x = time => pad.left + (width - pad.left - pad.right) * time / end;
    const y = value => height - pad.bottom - (height - pad.top - pad.bottom) * value / top;
    const picture = svg('svg', { width, height, role: 'img', tabindex: 0, 'aria-label': title + '. Arrow keys read it.' });
    for (const value of [0, top / 2, top]) {
      picture.append(svg('line', { class: 'chart-grid', x1: pad.left, x2: width - pad.right, y1: y(value), y2: y(value) }),
        svg('text', { x: pad.left - 6, y: y(value) + 4, 'text-anchor': 'end' }, format(value)));
    }
    const minutes = [1, 2, 5, 10, 20, 30, 60].find(step => end / 60 / step <= 6) ?? 120;
    for (let time = 0; time <= end; time += minutes * 60) {
      picture.append(svg('text', { x: x(time), y: height - 6, 'text-anchor': time ? 'middle' : 'start' }, time ? time / 60 + ' min' : '0'));
    }
    for (const { colour, values } of series) {
      picture.append(svg('path', { class: 'chart-line', stroke: colour, d: values.map((value, index) => (index ? 'L' : 'M') + x(times[index]).toFixed(1) + ' ' + y(value).toFixed(1)).join('') }));
    }
    const hair = svg('line', { class: 'chart-hair', y1: pad.top, y2: height - pad.bottom });
    const dots = series.map(({ colour }) => svg('circle', { class: 'chart-dot', r: 4, fill: colour }));
    picture.append(hair, ...dots);
    place = () => {
      hair.setAttribute('x1', x(times[at]));
      hair.setAttribute('x2', x(times[at]));
      dots.forEach((dot, index) => {
        dot.setAttribute('cx', x(times[at]));
        dot.setAttribute('cy', y(series[index].values[at]));
      });
    };
    picture.addEventListener('pointermove', event => {
      const time = (event.clientX - picture.getBoundingClientRect().left - pad.left) / (width - pad.left - pad.right) * end;
      show(times.reduce((best, each, index) => (Math.abs(each - time) < Math.abs(times[best] - time) ? index : best), 0));
    });
    picture.addEventListener('keydown', event => {
      const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
      if (!step) return;
      event.preventDefault();
      show(at + step);
    });
    frame.replaceChildren(picture);
    place();
  }

  let drawn = 0;
  new ResizeObserver(() => {
    if (frame.clientWidth === drawn) return;
    drawn = frame.clientWidth;
    draw();
  }).observe(frame);
  show(last);
  return el('figure', { class: 'chart' }, el('figcaption', {}, title), readout, frame);
}
