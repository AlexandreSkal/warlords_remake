// The style (skin) chosen for the buildings (T369). No DOM here, except the memory
// of the choice. `styles` is { race: [{ id, name, summary }] }, from /api/art-styles.
const key = 'hub-building-style';

// What the address says, else the last choice; '' is every style.
export function chosenStyle() {
  const asked = new URLSearchParams(location.search).get('style');
  if (asked !== null) return asked;
  try { return localStorage.getItem(key) ?? ''; } catch { return ''; }
}

// The address follows, so a reload or a shared link shows the same.
export function rememberStyle(style) {
  const url = new URL(location.href);
  if (url.searchParams.has('style')) {
    url.searchParams.set('style', style);
    history.replaceState(null, '', url);
  }
  try { localStorage.setItem(key, style); } catch { /* The choice lasts until the page is left. */ }
}

const applies = (entry, styles, style) => Boolean(style && entry.style && styles[entry.race]?.some(item => item.id === style));

// Units, and buildings of races without that style, are always there.
export const inStyle = (arts, styles, style) => arts.filter(entry => !applies(entry, styles, style) || entry.style === style);

const same = (a, b) => a.race === b.race && (a.unitId && b.unitId ? a.unitId === b.unitId : a.name === b.name);

// Buildings with art in other styles only, once each.
export function missingIn(arts, styles, style) {
  const others = arts.filter(entry => applies(entry, styles, style) && entry.style !== style
    && !arts.some(other => other.style === style && same(entry, other)));
  return others.filter((entry, index) => others.findIndex(other => same(entry, other)) === index);
}
