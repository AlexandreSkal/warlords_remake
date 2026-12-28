import { lightPicture } from '../art-data.js';
import { el, link } from '../dom.js';
import { artUrl } from '../art-data.js';

export const raceStyleLink = race => link('Art style of the race', '/races/' + race);

// How every unit of the race must look, with the approved units to follow
// (T159). Null when the race has no style yet.
export async function raceStylePanel(race) {
  const response = await fetch('/api/art-style/' + race);
  if (response.status === 404) return null;
  const data = await response.json();
  const block = (...children) => el('section', { class: 'panel race-style', 'aria-label': 'Art style' }, el('h2', {}, 'Art style'), ...children);
  if (!response.ok) return block(el('p', { role: 'alert' }, data?.error ?? 'Could not load the art style.'));
  const { style, references } = data;
  const facts = (entries, field) => el('dl', {}, entries.map(entry => el('div', {}, el('dt', {}, entry.name), el('dd', {}, entry[field]))));
  return block(
    el('p', {}, link('Reference and base prompt', '/races/' + race + '/reference')),
    el('p', {}, style.summary), el('p', { class: 'muted' }, style.basis),
    el('h3', {}, 'Approved units to follow'),
    references.length ? el('div', { class: 'race-style-references' }, references.map(unit => el('div', {},
      el('strong', {}, link(unit.name, artUrl(race, unit.unit))),
      el('div', { class: 'race-style-images' }, unit.images.map(image => el('a', { href: image.url },
        el('img', { src: image.url, ...lightPicture(image.url, image.hash, '16rem'), alt: unit.name + ' ' + image.name.replace(/\.\w+$/, '').replaceAll('-', ' '), loading: 'lazy' })))))))
      : el('p', { class: 'empty' }, 'No approved unit yet.'),
    el('h3', {}, 'Body and proportions'), facts(style.body, 'value'),
    ...(style.face ? [el('h3', {}, 'Face'), facts(style.face, 'value')] : []),
    ...(style.sources ? [el('h3', {}, 'Where it comes from'), el('dl', {}, style.sources.map(source => el('div', {},
      el('dt', {}, source.url ? el('a', { href: source.url, rel: 'noreferrer' }, source.name) : source.name), el('dd', {}, source.take))))] : []),
    el('h3', {}, 'Colours'),
    el('ul', { class: 'race-style-palette' }, style.palette.map(colour => el('li', {},
      el('span', { class: 'race-style-swatch', style: 'background:' + colour.hex, 'aria-hidden': 'true' }),
      el('span', {}, el('strong', {}, colour.name), ' ', el('code', {}, colour.hex), el('br'), el('small', {}, colour.use))))),
    el('h3', {}, 'Rules'), facts(style.rules, 'text'));
}
