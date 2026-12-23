import assert from 'node:assert/strict';
import test from 'node:test';
import { buildTree, layoutTree, lineage } from '../public/art-tree.js';

// 'concept/axe': [versions] with each version as [id, basedOn, sources, verdict].
function art(slots, approved = {}) {
  return { race: 'dwarves', unit: 'x', slots: Object.fromEntries(Object.entries(slots).map(([key, versions]) => [key, {
    approved: approved[key] ?? null, status: 'review', requests: [],
    versions: versions.map(([id, basedOn = null, sources, result = 'pass']) =>
      ({ id, basedOn, files: [], verdict: { result }, ...(sources ? { sources } : {}) })),
  }])) };
}
const edges = tree => tree.edges.map(({ from, to }) => from + ' > ' + to).sort();
const node = (tree, ref) => tree.nodes.find(entry => entry.ref === ref);

const dwarf = () => art({
  'concept/body': [['v001']],
  'concept/axe': [['v001']],
  'concept/axe-t2': [['v001', null, ['concept/axe@v001']]],
  'model/body': [['v001', null, ['concept/body@v001']], ['v002', 'v001'], ['v003', 'v002', undefined, 'hard_fail']],
  'model/axe': [['v001', null, ['concept/axe@v001']]],
  'rig/body': [['v001', null, ['model/body@v001', 'model/axe@v001']], ['v002', 'v001']],
  'animation/walk': [['v001', null, ['rig/body@v001']]],
  'animation/old': [['v001']],
}, { 'rig/body': 'v002', 'animation/walk': 'v001' });

test('a slot shows its latest version that did not fail, joined through the hidden ones', () => {
  const tree = buildTree(dwarf());
  assert.equal(tree.nodes.filter(entry => entry.key === 'model/body').length, 1);
  assert.equal(node(tree, 'model/body@v002').hidden, 2);
  assert.deepEqual(edges(tree), [
    'concept/axe@v001 > concept/axe-t2@v001', 'concept/axe@v001 > model/axe@v001', 'concept/body@v001 > model/body@v002',
    'model/axe@v001 > rig/body@v002', 'model/body@v002 > rig/body@v002', 'rig/body@v002 > animation/walk@v001',
  ]);
});

test('an open slot shows every version in its order', () => {
  const tree = buildTree(dwarf(), { open: new Set(['model/body']) });
  assert.equal(tree.nodes.filter(entry => entry.key === 'model/body').length, 3);
  assert.ok(edges(tree).includes('model/body@v001 > model/body@v002'));
  assert.ok(edges(tree).includes('model/body@v001 > rig/body@v002'));
  assert.equal(buildTree(dwarf(), { all: true }).nodes.length, 11);
});

test('states tell the path in use, what waits and what was left behind', () => {
  const tree = buildTree(dwarf(), { all: true });
  assert.equal(node(tree, 'rig/body@v002').state, 'approved');
  assert.equal(node(tree, 'rig/body@v001').state, 'used');
  assert.equal(node(tree, 'concept/axe@v001').state, 'used');
  assert.equal(node(tree, 'concept/axe-t2@v001').state, 'review');
  assert.equal(node(tree, 'model/body@v003').state, 'failed');
  assert.equal(node(tree, 'model/body@v002').state, 'review');
  const replaced = buildTree(art({ 'concept/body': [['v001'], ['v002']] }), { all: true });
  assert.deepEqual(replaced.nodes.map(entry => entry.state), ['old', 'review']);
  assert.equal(node(tree, 'animation/old@v001').unknown, true);
  assert.equal(node(tree, 'concept/body@v001').unknown, false);
  assert.equal(node(tree, 'animation/walk@v001').unknown, false);
});

test('a version that returns to an earlier stage never makes a loop', () => {
  // views come from model v001, and model v002 comes from those views.
  const looped = art({
    'concept/axe': [['v001']],
    'model/axe': [['v001', null, ['concept/axe@v001']], ['v002', 'v001', ['views/axe@v001']]],
    'views/axe': [['v001', null, ['model/axe@v001']]],
  });
  assert.deepEqual(edges(buildTree(looped)), ['concept/axe@v001 > views/axe@v001', 'views/axe@v001 > model/axe@v002']);
  // Old records: a basedOn that names a later or missing version is ignored.
  const odd = art({ 'rig/body': [['v001', 'v002'], ['v002', 'v001'], ['v003', 'v009']] });
  assert.deepEqual(edges(buildTree(odd, { all: true })), ['rig/body@v001 > rig/body@v002']);
});

test('the lineage of a card is everything before and after it', () => {
  const tree = buildTree(dwarf());
  assert.deepEqual([...lineage(tree, 'model/axe@v001')].sort(),
    ['animation/walk@v001', 'concept/axe@v001', 'model/axe@v001', 'rig/body@v002']);
});

test('a line kept from a hidden version goes when the path already shows', () => {
  // The assembled v002 came from the rig, which holds the axe; v001 was put together by hand.
  const tree = buildTree(art({
    'model/axe': [['v001']],
    'rig/body': [['v001', null, ['model/axe@v001']]],
    'model/assembled': [['v001', null, ['model/axe@v001']], ['v002', 'v001', ['rig/body@v001']]],
  }));
  assert.deepEqual(edges(tree), ['model/axe@v001 > rig/body@v001', 'rig/body@v001 > model/assembled@v002']);
});

test('a tall tree is folded: many leaves use two columns and separate trees sit side by side', () => {
  const slots = { 'rig/body': [['v001']] };
  for (let index = 0; index < 11; index += 1) slots['animation/a' + index] = [['v001', null, ['rig/body@v001']]];
  for (let index = 0; index < 6; index += 1) slots['concept/option-' + index] = [['v001']];
  const { rows, columns } = layoutTree(buildTree(art(slots)));
  assert.ok(rows <= 7, 'rows ' + rows);
  assert.ok(columns <= 5, 'columns ' + columns);
});

test('the layout runs left to right without cards on top of each other', () => {
  for (const options of [{}, { all: true }]) {
    const tree = buildTree(dwarf(), options);
    const { places, columns, rows } = layoutTree(tree);
    assert.equal(places.size, tree.nodes.length);
    for (const { from, to } of tree.edges) assert.ok(places.get(from).column < places.get(to).column, from + ' > ' + to);
    const spots = [...places.values()];
    for (const spot of spots) {
      assert.ok(spot.row >= 0 && spot.row <= rows - 1 + 1e-9 && spot.column < columns);
      assert.ok(spots.every(other => other === spot || other.column !== spot.column || Math.abs(other.row - spot.row) >= 1 - 1e-9));
    }
  }
  assert.deepEqual(layoutTree(buildTree(art({}))), { places: new Map(), columns: 0, rows: 0 });
});
