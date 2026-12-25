import { el } from '../dom.js';
import { artName, grownLevels } from '../art-compare.js';

// The WBC2 pictures of a building that grows, one for each level (T243). `note`
// adds what goes under a level; `only` lists the levels wanted. Null for units and buildings of one level.
export function levelPictures(record, note = () => null, only = null) {
  const levels = grownLevels(record).filter(level => !only || only.includes(level.level));
  if (!levels.length) return null;
  return el('div', { class: 'building-levels' }, levels.map(level => el('figure', {},
    level.icon ? el('img', { src: '/reference-assets/' + level.icon, alt: artName(record) + ' · Level ' + level.level, loading: 'lazy' }) : null,
    el('figcaption', {}, el('strong', {}, 'Level ' + level.level), note(level)))));
}
