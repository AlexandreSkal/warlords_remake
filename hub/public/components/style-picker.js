// The dropdown that chooses the style (skin) of the buildings (T369).
import { el } from '../dom.js';
import { api } from '../api.js';
import { rememberStyle } from '../building-styles.js';

export const allStyles = () => api('/api/art-styles');
// { style, styles: [{ id, name, summary, art }] } of one building, by its art or catalog id.
export const stylesOf = (race, unit, name) =>
  api('/api/art-styles/' + race + '/' + unit + (name ? '?' + new URLSearchParams({ name }) : ''));

// `all` adds a first choice that leaves nothing out. The choice is remembered.
export function stylePicker(styles, value, change, { all = false } = {}) {
  const summary = el('p', { class: 'muted', id: 'building-style-summary' });
  const select = el('select', { id: 'building-style', 'aria-describedby': summary.id },
    all ? el('option', { value: '' }, 'All styles') : null,
    styles.map(style => el('option', { value: style.id }, style.name + (style.art === null ? ' (not made yet)' : ''))));
  const describe = () => { summary.textContent = styles.find(style => style.id === select.value)?.summary ?? ''; };
  select.value = value;
  describe();
  select.addEventListener('change', () => {
    rememberStyle(select.value);
    describe();
    change(select.value);
  });
  return el('div', { class: 'style-picker' }, el('label', { for: select.id }, 'Building style'), select, summary);
}
