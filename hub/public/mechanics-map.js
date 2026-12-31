// The map of every game mechanic (T251), content/mechanics-map/. No DOM here:
// pages/mechanics-map.js draws it and server/schema/mechanics-map.js checks it.

export const segments = ['economy', 'match', 'construction', 'production', 'combat', 'control',
  'terrain', 'vision', 'weather', 'attributes', 'heroes', 'magic', 'neutral'];
export const origins = ['wbc2', 'aoe2', 'own'];
export const decisions = ['same', 'changed', 'own', 'unused', 'later', 'open'];
export const certainties = ['confirmed', 'observed', 'manual', 'guess'];
export const unrealStates = ['none', 'partial', 'done'];

export const refOf = (segment, mechanic) => segment.id + '/' + mechanic.id;

export function countStates(mechanics) {
  const counts = { total: mechanics.length, done: 0, partial: 0, none: 0, open: 0 };
  for (const { decision, unreal } of mechanics) {
    counts[unreal.state] += 1;
    if (decision === 'open') counts.open += 1;
  }
  return counts;
}

// The segments with only the mechanics that pass. Empty lists let all pass;
// every word of `text` must be somewhere in the mechanic or its segment.
export function filterMap(segments, { decisions = [], states = [], first = false, text = '' } = {}) {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  return segments.map(segment => ({ ...segment, mechanics: segment.mechanics.filter(mechanic => {
    if (decisions.length && !decisions.includes(mechanic.decision)) return false;
    if (states.length && !states.includes(mechanic.unreal.state)) return false;
    if (first && mechanic.firstPlayable !== true) return false;
    const { id, name, group, wbc2, ours, question, unreal } = mechanic;
    const all = [segment.name, id, name, group, wbc2?.rule, ours?.rule, question?.text, question?.recommendation, unreal.note].join(' ').toLowerCase();
    return words.every(word => all.includes(word));
  }) })).filter(segment => segment.mechanics.length);
}

// ref -> the refs it links to and those that link to it.
export function linksOf(segments) {
  const links = new Map(segments.flatMap(segment => segment.mechanics.map(mechanic => [refOf(segment, mechanic), new Set()])));
  for (const segment of segments) {
    for (const mechanic of segment.mechanics) {
      const from = refOf(segment, mechanic);
      for (const to of mechanic.links) {
        if (!links.has(to) || to === from) continue;
        links.get(from).add(to);
        links.get(to).add(from);
      }
    }
  }
  return ref => [...links.get(ref) ?? []];
}

export const card = { width: 208, height: 104, gap: 12 };
export const box = { title: 64, padding: 14, gap: 24 };
const narrow = 700; // px of view under which segments stack

const inGroups = mechanics => [...Map.groupBy(mechanics, mechanic => mechanic.group ?? '').values()].flat();

const step = { x: card.width + card.gap, y: card.height + card.gap };
const widthOf = across => 2 * box.padding + across * step.x - card.gap;

// Segments side by side, each at most `across` cards wide and `rows` high,
// going on in a new row of segments where the next would pass `limit`.
function pack(segments, { across = Infinity, rows = Infinity, limit }, measureOnly = false) {
  const boxes = [];
  const places = new Map();
  const size = { width: 0, height: 0 };
  let [left, top] = [0, 0];
  for (const segment of segments) {
    const count = segment.mechanics.length;
    const wide = Number.isFinite(rows) ? Math.ceil(count / rows) : across;
    const [width, height] = [widthOf(wide), box.title + Math.ceil(count / wide) * step.y - card.gap + box.padding];
    if (left && left + width > limit) [left, top] = [0, size.height + box.gap];
    if (!measureOnly) boxes.push({ id: segment.id, x: left, y: top, width, height });
    if (!measureOnly) inGroups(segment.mechanics).forEach((mechanic, index) => places.set(refOf(segment, mechanic), {
      x: left + box.padding + index % wide * step.x, y: top + box.title + Math.floor(index / wide) * step.y }));
    size.width = Math.max(size.width, left + width);
    size.height = Math.max(size.height, top + height);
    left += width + box.gap;
  }
  return { boxes, places, size };
}

// Where everything goes, in the shape that shows it largest in `view`.
export function layoutMap(segments, view) {
  if (view.width < narrow) return pack(segments, { across: 2, limit: 0 });
  let best;
  let bestScale = 0;
  const most = Math.max(...segments.map(segment => segment.mechanics.length));
  for (let rows = 1; rows <= most; rows += 1) {
    for (let wide = 1; wide <= 40; wide += 1) {
      const candidate = { rows, limit: widthOf(wide) };
      const layout = pack(segments, candidate, true);
      const scale = Math.min(1, view.width / layout.size.width, view.height / layout.size.height);
      if (scale > bestScale) [best, bestScale] = [candidate, scale];
    }
  }
  return best ? pack(segments, best) : undefined;
}

// The nearest card in the direction of an arrow key, or the same one.
export function neighbour(places, ref, key) {
  const [dx, dy] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[key];
  const from = places.get(ref);
  let [best, least] = [ref, Infinity];
  for (const [other, place] of places) {
    const [x, y] = [place.x - from.x, place.y - from.y];
    const ahead = x * dx + y * dy;
    const distance = ahead + 3 * Math.abs(x * dy + y * dx);
    if (ahead > 0 && distance < least) [best, least] = [other, distance];
  }
  return best;
}
