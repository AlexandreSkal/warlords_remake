import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { heading } from '../components/page.js';
import { regionTable, shot } from '../components/ui-shot.js';

const rerun = 'Run reverse-engineering/scripts/extract_aoe2.py (see reverse-engineering/notes/aoe2.md).';

// Where a box sits on its screen, in words: "bottom left", "top centre".
function place([x, y, w, h], { width, height }) {
  const third = (value, size, words) => words[Math.min(2, Math.floor((value / size) * 3))];
  const row = third(y + h / 2, height, ['top', 'middle', 'bottom']);
  const column = third(x + w / 2, width, ['left', 'centre', 'right']);
  return row === 'middle' && column === 'centre' ? 'centre' : row + ' ' + column;
}

function screenSection(screen) {
  const picture = screen.image
    ? el('figure', {}, shot(screen, screen.image),
      el('figcaption', {}, 'Rebuilt from the game\'s layout files and panel textures, not a screenshot'))
    : empty('No image for this screen. ' + rerun);
  return el('section', { class: 'panel', 'aria-labelledby': 'screen-' + screen.id },
    el('h2', { id: 'screen-' + screen.id }, screen.title),
    el('p', {}, screen.notes), picture,
    screen.sprites.length ? el('div', { class: 'ui-sprites ui-sprites-small' },
      screen.sprites.map(sprite => el('img', { src: sprite, alt: '', loading: 'lazy' }))) : null,
    regionTable(screen));
}

function compareSection(data) {
  const aoe2Screen = data.screens[0];
  const numbered = side => data.compare.map((row, index) => row[side] && { ...row[side], number: index + 1 }).filter(Boolean);
  const wbc2Regions = numbered('wbc2').filter(region => region.screen === data.wbc2.id);
  const wbc2Frame = { frame: [0, 0, data.wbc2.screen.width, data.wbc2.screen.height], title: 'WBC2 HUD' };
  const figure = (title, src, screen, regions) => el('figure', {},
    src ? shot(screen, src, { regions, alt: title, maxWidth: 640 }) : empty('No ' + title + ' image.'),
    el('figcaption', {}, title));
  const describe = (region, screen) => region
    ? [region.label, el('br'), el('small', {}, place(region.box, screen)
      + (region.screen && region.screen !== data.wbc2.id ? ' (screen ' + region.screen + ')' : ''))]
    : 'None';
  return el('section', { class: 'panel', 'aria-labelledby': 'compare' },
    el('h2', { id: 'compare' }, 'WBC2 and AoE2 side by side'),
    el('p', {}, 'The same numbers mark the same job on both screens. Positions are thirds of each screen.'),
    el('div', { class: 'ui-compare' },
      figure('WBC2 HUD', data.wbc2.image, wbc2Frame, wbc2Regions),
      figure('AoE2 HUD', aoe2Screen?.image, aoe2Screen ?? { frame: [0, 0, 1, 1] }, numbered('aoe2'))),
    el('div', { class: 'ui-table-wrap' }, el('table', {},
      el('caption', {}, 'HUD jobs in WBC2 and AoE2'),
      el('thead', {}, el('tr', {}, ['#', 'Job', 'WBC2', 'AoE2', 'Note'].map(label => el('th', { scope: 'col' }, label)))),
      el('tbody', {}, data.compare.map((row, index) => el('tr', {},
        el('td', {}, String(index + 1)), el('th', { scope: 'row' }, row.topic),
        el('td', {}, describe(row.wbc2, data.wbc2.screen)), el('td', {}, describe(row.aoe2, data.screen)),
        el('td', {}, row.note)))))));
}

export default async function referenceAoe2Ui() {
  main.append(link('Reference: AoE2', '/reference/aoe2'));
  heading('AoE2 user interface');
  const data = await api('/api/reference/aoe2/ui');
  main.append(el('p', {}, data.observed));
  if (data.missing) {
    main.append(el('p', { class: 'empty', role: 'status' }, 'AoE2 interface images are not extracted. ' + rerun));
  }
  main.append(el('nav', { 'aria-label': 'Sections' }, el('ul', {},
    data.screens.map(screen => el('li', {}, link(screen.title, '#screen-' + screen.id))),
    el('li', {}, link('WBC2 and AoE2 side by side', '#compare')),
    el('li', {}, link('Screenshots to capture', '#captures')))));
  main.append(...data.screens.map(screenSection), compareSection(data),
    el('section', { class: 'panel', 'aria-labelledby': 'captures' },
      el('h2', { id: 'captures' }, 'Screenshots to capture'),
      el('p', {}, 'Nothing here was seen in play. These captures from the owner would confirm the layout:'),
      el('ol', {}, data.captures.map(text => el('li', {}, text)))));
}
