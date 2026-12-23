// The genealogy of a unit's art as a graph (T148). No DOM here: pages/art-tree.js draws it.
// A version is named by its ref, 'concept/axe@v001'. Its parents are the
// earlier version it was based on in its slot and its `sources` in other slots.

export const refOf = (key, id) => key + '@' + id;
const failed = version => version.verdict?.result === 'hard_fail';
const number = id => Number(id.slice(1));

function readVersions(art) {
  const versions = new Map();
  for (const [key, slot] of Object.entries(art.slots)) {
    for (const version of slot.versions) versions.set(refOf(key, version.id), { ref: refOf(key, version.id), key, slot, version, parents: [] });
  }
  for (const entry of versions.values()) {
    const { key, version } = entry;
    // Some old records name a version of another slot in basedOn: only an earlier one counts.
    const based = version.basedOn && number(version.basedOn) < number(version.id) ? [refOf(key, version.basedOn)] : [];
    entry.parents = [...new Set([...based, ...(version.sources ?? [])])].filter(ref => versions.has(ref) && ref !== entry.ref);
  }
  return versions;
}

function reach(start, next) {
  const seen = new Set(start);
  const todo = [...start];
  while (todo.length) {
    for (const ref of next(todo.pop())) {
      if (!seen.has(ref)) {
        seen.add(ref);
        todo.push(ref);
      }
    }
  }
  return seen;
}

// approved; used: something approved came from it; review: the newest that
// still can be approved; failed: refused by its author; old: replaced.
function stateOf({ slot, version, ref }, used) {
  if (version.id === slot.approved) return 'approved';
  if (failed(version)) return 'failed';
  if (used.has(ref)) return 'used';
  return version === slot.versions.findLast(entry => !failed(entry)) ? 'review' : 'old';
}

// Cards and lines. A slot shows one version unless its key is in `open` or
// `all` is set; lines pass through the hidden versions to the next card.
export function buildTree(art, { open = new Set(), all = false } = {}) {
  const versions = readVersions(art);
  const parentsOf = ref => versions.get(ref).parents;
  const approved = [...versions.values()].filter(entry => entry.version.id === entry.slot.approved).map(entry => entry.ref);
  const used = reach(approved, parentsOf);
  const nodes = [];
  const cardOf = new Map(); // slot key -> the only card of a closed slot
  for (const [key, slot] of Object.entries(art.slots)) {
    if (!slot.versions.length) continue;
    const isOpen = all || open.has(key);
    const shown = isOpen ? slot.versions : [slot.versions.findLast(version => !failed(version)) ?? slot.versions.at(-1)];
    for (const version of shown) {
      const entry = versions.get(refOf(key, version.id));
      const [stage, name] = key.split('/');
      nodes.push({ ref: entry.ref, key, stage, name, version, slot, state: stateOf(entry, used),
        hidden: slot.versions.length - shown.length,
        // Concepts may start a tree; anything else should say what it was made from.
        unknown: stage !== 'concept' && !hasSource(entry.ref, versions) });
      if (!isOpen) cardOf.set(key, entry.ref);
    }
  }
  const visible = new Set(nodes.map(node => node.ref));
  const incoming = new Map(nodes.map(node => [node.ref, new Set()]));
  const above = ref => reach([ref], parent => incoming.get(parent));
  const inherited = []; // lines that only a hidden version of the card had
  for (const { ref } of nodes) {
    const seen = new Set([ref]);
    const direct = new Set(parentsOf(ref));
    const visit = parent => {
      if (seen.has(parent)) return;
      seen.add(parent);
      // A hidden version stands behind the card of its slot, unless that card came later.
      const card = visible.has(parent) ? parent : cardOf.get(versions.get(parent).key);
      if (card !== ref && !above(card).has(ref) && !reach([card], parentsOf).has(ref)) {
        incoming.get(ref).add(card);
        if (!direct.has(parent)) inherited.push([card, ref]);
      }
      else parentsOf(parent).forEach(visit);
    };
    parentsOf(ref).forEach(visit);
  }
  // Those are noise when the other lines already lead there.
  for (const [from, to] of inherited) {
    incoming.get(to).delete(from);
    if (!above(to).has(from)) incoming.get(to).add(from);
  }
  return { nodes, edges: [...incoming].flatMap(([to, from]) => [...from].map(parent => ({ from: parent, to }))) };
}

// True when the version, or one it was based on, names an origin outside its slot.
function hasSource(ref, versions) {
  const { key } = versions.get(ref);
  return [...reach([ref], parent => versions.get(parent).parents)].some(parent => versions.get(parent).key !== key);
}

const neighbours = (edges, side, other) => {
  const map = new Map();
  for (const edge of edges) map.set(edge[side], [...(map.get(edge[side]) ?? []), edge[other]]);
  return ref => map.get(ref) ?? [];
};

// The refs of a card, everything it came from and everything made from it.
export function lineage({ edges }, ref) {
  return new Set([...reach([ref], neighbours(edges, 'to', 'from')), ...reach([ref], neighbours(edges, 'from', 'to'))]);
}

const mean = values => values.reduce((sum, value) => sum + value, 0) / values.length;

// Puts a column's cards as near as possible to the rows they want, one row apart.
function settle(column, wanted, rows) {
  const order = column.map(ref => [ref, wanted(ref)]).sort((a, b) => a[1] - b[1]);
  let last = -Infinity;
  const placed = order.map(([, row]) => (last = Math.max(row, last + 1)));
  const shift = mean(order.map(([, row], index) => row - placed[index]));
  order.forEach(([ref], index) => rows.set(ref, placed[index] + shift));
}

const tall = 6; // rows a column may have before its leaves move on

// A place { column, row } per card. Every line goes to a later column. Groups
// of cards with no line between them follow each other, the largest first,
// and small ones stack.
export function layoutTree({ nodes, edges }) {
  const parents = neighbours(edges, 'to', 'from');
  const children = neighbours(edges, 'from', 'to');
  const columnOf = new Map();
  const column = ref => {
    if (!columnOf.has(ref)) columnOf.set(ref, Math.max(-1, ...parents(ref).map(column)) + 1);
    return columnOf.get(ref);
  };
  nodes.forEach(node => column(node.ref));
  const groups = [];
  const grouped = new Set();
  for (const { ref } of nodes) {
    if (grouped.has(ref)) continue;
    const members = reach([ref], entry => [...parents(entry), ...children(entry)]);
    members.forEach(entry => grouped.add(entry));
    groups.push(nodes.map(node => node.ref).filter(entry => members.has(entry)));
  }
  groups.sort((a, b) => b.length - a.length);
  const places = new Map();
  let [left, top, width, shelf] = [0, 0, 0, tall];
  for (const group of groups) {
    const columns = [];
    for (const ref of group) (columns[columnOf.get(ref)] ??= []).push(ref);
    for (let index = 0; index < columns.length; index += 1) {
      const extra = columns[index].filter(ref => !children(ref).length).slice(tall - columns[index].length);
      if (columns[index].length <= tall || !extra.length) continue;
      columns[index] = columns[index].filter(ref => !extra.includes(ref));
      (columns[index + 1] ??= []).push(...extra);
    }
    const rows = new Map();
    columns.forEach(refs => refs.forEach((ref, index) => rows.set(ref, index)));
    const near = next => ref => next(ref).length ? mean(next(ref).map(entry => rows.get(entry))) : rows.get(ref);
    for (let pass = 0; pass < 4; pass += 1) {
      columns.forEach(refs => settle(refs, near(parents), rows));
      columns.toReversed().forEach(refs => settle(refs, near(children), rows));
    }
    const first = Math.min(...rows.values());
    const height = Math.max(...rows.values()) - first + 1;
    shelf = Math.max(shelf, height);
    if (top && top + height > shelf + 1e-9) [left, top, width] = [left + width + 0.4, 0, 0];
    columns.forEach((refs, index) => refs.forEach(ref => places.set(ref, { column: left + index, row: top + rows.get(ref) - first })));
    top += height;
    width = Math.max(width, columns.length);
  }
  const spots = [...places.values()];
  return { places, columns: Math.max(-1, ...spots.map(spot => spot.column)) + 1, rows: Math.max(-1, ...spots.map(spot => spot.row)) + 1 };
}
