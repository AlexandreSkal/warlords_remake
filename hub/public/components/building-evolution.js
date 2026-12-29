// How a building grows (T624): our picture of every level, under the WBC2 ones of its card,
// and the upgrades it sells, each beside the WBC2 original.
import { el, link } from '../dom.js';
import { api } from '../api.js';
import { artUrl, lightPicture } from '../art-data.js';
import { artName, grownLevels } from '../art-compare.js';
import { upgradeCards } from './upgrades.js';

const figure = (image, name, caption) => el('figure', {}, el('img', { ...image, alt: name, loading: 'lazy' }), el('figcaption', {}, caption));

const labelOf = ({ styleName }) => 'Ours' + (styleName ? ' · style ' + styleName : '');

function ourPicture(record, ours, { level, image, sha, approved }, caption, end = '') {
  return figure({ src: image, ...lightPicture(image, sha, '15rem') }, artName(record) + ', ' + labelOf(ours) + end,
    [el('strong', {}, caption), approved ? null : el('span', { class: 'muted' }, 'Not approved yet')].filter(Boolean));
}

// One row for each style, in the columns of the WBC2 levels.
const ourLevels = (race, record, ours) => el('section', { 'aria-label': artName(record) + ', ' + labelOf(ours) },
  el('h4', {}, link(labelOf(ours), artUrl(race, ours.unit))),
  el('div', { class: 'building-levels building-levels-ours' }, ours.levels.map(level =>
    ourPicture(record, ours, level, 'Level ' + level.level, ' · Level ' + level.level))));

// A building of one level: WBC2 and ours side by side.
const sideBySide = (race, record, all) => el('div', { class: 'building-levels building-levels-ours' },
  record.icon ? figure({ src: '/reference-assets/' + record.icon, class: 'original' }, artName(record) + ', WBC2 original', el('strong', {}, 'WBC2')) : null,
  all.map(ours => ourPicture(record, ours, ours.levels[0], link(labelOf(ours), artUrl(race, ours.unit)))));

// What goes at the end of the card of a building; null when there is nothing to show.
export function evolutionPart(race, record, { buildings }) {
  const found = buildings[record.code?.toLowerCase()] ?? buildings[record.id];
  if (!found) return null;
  const { ours, upgrades } = found;
  const grows = grownLevels(record).length > 0 || ours.some(({ levels }) => levels.length > 1);
  return el('div', { class: 'building-evolution' },
    grows ? ours.map(entry => ourLevels(race, record, entry)) : ours.length ? sideBySide(race, record, ours) : null,
    upgrades.length ? el('section', { 'aria-label': artName(record) + ', upgrades' },
      el('h4', {}, 'Upgrades'), el('p', { class: 'muted' }, 'Left: ours. Right: the WBC2 original.'), upgradeCards(upgrades)) : null);
}

// The card still shows without them.
export const loadEvolution = race => api('/api/building-evolution/' + race).catch(() => ({ buildings: {} }));
