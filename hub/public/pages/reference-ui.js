import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { heading } from '../components/page.js';

const percent = value => (Math.round(value * 10000) / 100) + '%';

// The image covers screen.frame; regions are boxes in 1024x768 screen pixels.
function shot(screen, src) {
  const [left, top, width, height] = screen.frame;
  const boxes = screen.regions.map(({ box: [x, y, w, h] }, index) => el('span', {
    class: 'ui-region', 'aria-hidden': 'true',
    style: `left: ${percent((x - left) / width)}; top: ${percent((y - top) / height)}; `
      + `width: ${percent(w / width)}; height: ${percent(h / height)}`,
  }, el('span', { class: 'ui-region-number' }, String(index + 1))));
  const small = width < 600;
  return el('div', {
    class: 'ui-shot' + (small ? ' ui-shot-detail' : ''),
    style: `max-width: ${Math.min(1024, small ? width * 3 : width)}px`,
  }, el('img', { src, alt: screen.title, width, height }), boxes);
}

function regionTable(screen) {
  if (!screen.regions.length) return null;
  return el('div', { class: 'ui-table-wrap' }, el('table', {},
    el('caption', {}, 'Regions of ' + screen.title),
    el('thead', {}, el('tr', {}, ['#', 'Region', 'Position (x, y)', 'Size (w × h)', 'What sits there']
      .map(label => el('th', { scope: 'col' }, label)))),
    el('tbody', {}, screen.regions.map(({ label, box: [x, y, w, h], text }, index) => el('tr', {},
      el('td', {}, String(index + 1)), el('th', { scope: 'row' }, label),
      el('td', {}, `${x}, ${y}`), el('td', {}, `${w} × ${h}`), el('td', {}, text ?? ''))))));
}

function screenSection(screen) {
  const bitmap = 'Interface bitmap from the game files, not a screenshot';
  // A fallback bitmap has no regions on it: show it at its own size.
  const picture = screen.image
    ? el('figure', {}, shot(screen, screen.image),
      el('figcaption', {}, screen.image.includes('/sprites/') ? bitmap : 'Screenshot'))
    : screen.fallback
      ? el('figure', {}, el('img', { class: 'ui-bitmap', src: screen.fallback, alt: screen.title }), el('figcaption', {}, bitmap))
      : empty('No image for this screen. Run reverse-engineering/scripts/capture_ui.py collect.');
  return el('section', { class: 'panel', 'aria-labelledby': 'screen-' + screen.id },
    el('h2', { id: 'screen-' + screen.id }, screen.title),
    el('p', {}, screen.notes), picture,
    screen.sprites.length ? el('div', { class: 'ui-sprites' },
      screen.sprites.map(sprite => el('img', { src: sprite, alt: '', loading: 'lazy' }))) : null,
    regionTable(screen));
}

function hotkeySection(hotkeys) {
  return el('section', { class: 'panel', 'aria-labelledby': 'hotkeys' },
    el('h2', { id: 'hotkeys' }, 'Hot keys'),
    hotkeys ? el('p', {}, 'From the manual (Battlecry II Appendix, Hot Keys and Shortcuts).') : null,
    hotkeys
      ? hotkeys.map(({ section, rows }) => el('table', {},
        el('caption', {}, section),
        el('thead', {}, el('tr', {}, el('th', { scope: 'col' }, 'Action'), el('th', { scope: 'col' }, 'Key'))),
        el('tbody', {}, rows.map(({ action, key }) => el('tr', {}, el('td', {}, action), el('td', {}, el('kbd', {}, key)))))))
      : empty('Hot keys are not extracted. Run reverse-engineering/scripts/capture_ui.py collect.'));
}

export default async function referenceUi() {
  main.append(link('Reference: WBC2', '/reference'));
  heading('WBC2 user interface');
  const data = await api('/api/reference/ui');
  main.append(el('p', {}, data.observed));
  if (data.missing) {
    main.append(el('p', { class: 'empty', role: 'status' },
      'WBC2 interface images are not extracted. Run reverse-engineering/scripts/capture_ui.py collect '
      + '(see reverse-engineering/notes/wbc2-ui.md).'));
  }
  main.append(el('nav', { 'aria-label': 'Screens' }, el('ul', {},
    data.screens.map(screen => el('li', {}, link(screen.title, '#screen-' + screen.id))),
    el('li', {}, link('Hot keys', '#hotkeys')))));
  main.append(...data.screens.map(screenSection), hotkeySection(data.hotkeys));
}
