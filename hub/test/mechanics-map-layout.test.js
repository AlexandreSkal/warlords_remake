import assert from 'node:assert/strict';
import test from 'node:test';
import { card, countStates, filterMap, layoutMap, linksOf, neighbour } from '../public/mechanics-map.js';

const mechanic = (id, extra = {}) => ({ id, name: 'Name of ' + id, decision: 'same', unreal: { state: 'none' }, links: [], firstPlayable: false, ...extra });
const map = () => [
  { id: 'economy', name: 'Economy', mechanics: [
    mechanic('income', { group: 'Mines', links: ['match/limit', 'magic/ghost'], unreal: { state: 'done' }, firstPlayable: true }),
    mechanic('trade', { group: 'Market', decision: 'open', question: { text: 'Do caravans exist?' } }),
    mechanic('dry', { group: 'Mines', decision: 'changed', wbc2: { rule: 'Workers leave' }, ours: { rule: 'Pays 25%' }, unreal: { state: 'partial' } })] },
  { id: 'match', name: 'Match', mechanics: [mechanic('limit')] },
];
const ids = segments => segments.flatMap(segment => segment.mechanics.map(entry => segment.id + '/' + entry.id));

test('states and open questions are counted', () => {
  assert.deepEqual(countStates(map()[0].mechanics), { total: 3, done: 1, partial: 1, none: 1, open: 1 });
});

test('filters join by kind, and search reads the rules, the question and the segment', () => {
  const find = filter => ids(filterMap(map(), filter));
  assert.deepEqual(find({}), ['economy/income', 'economy/trade', 'economy/dry', 'match/limit']);
  assert.deepEqual(find({ decisions: ['open', 'changed'] }), ['economy/trade', 'economy/dry']);
  assert.deepEqual(find({ decisions: ['open', 'changed'], states: ['partial'] }), ['economy/dry']);
  assert.deepEqual(find({ first: true }), ['economy/income']);
  assert.deepEqual(find({ text: 'CARAVANS' }), ['economy/trade']);
  assert.deepEqual(find({ text: 'pays 25' }), ['economy/dry']);
  assert.deepEqual(find({ text: 'economy mines' }), ['economy/income', 'economy/dry']);
  assert.equal(filterMap(map(), { text: 'limit' }).length, 1); // a segment with nothing left goes away
});

test('a link counts from both ends and only when its mechanic exists', () => {
  const links = linksOf(map());
  assert.deepEqual(links('economy/income'), ['match/limit']);
  assert.deepEqual(links('match/limit'), ['economy/income']);
  assert.deepEqual(links('economy/dry'), []);
});

const many = Array.from({ length: 12 }, (_, index) => ({ id: 's' + index, name: 'S', mechanics:
  Array.from({ length: 5 + (index * 7) % 24 }, (_, entry) => mechanic('m' + entry, { group: 'g' + entry % 3 })) }));

test('twelve segments of 200 cards fill the view without overlapping', () => {
  const view = { width: 1000, height: 650 };
  const { size, boxes, places } = layoutMap(many, view);
  assert.equal(places.size, many.reduce((sum, segment) => sum + segment.mechanics.length, 0));
  const inside = (place, box) => place.x >= box.x && place.y >= box.y && place.x + card.width <= box.x + box.width && place.y + card.height <= box.y + box.height;
  for (const box of boxes) {
    assert.ok(box.x >= 0 && box.y >= 0 && box.x + box.width <= size.width && box.y + box.height <= size.height);
    for (const [ref, place] of places) if (ref.startsWith(box.id + '/')) assert.ok(inside(place, box), ref);
    for (const other of boxes) {
      assert.ok(other === box || other.x >= box.x + box.width || box.x >= other.x + other.width || other.y >= box.y + box.height || box.y >= other.y + other.height);
    }
  }
  assert.ok(Math.min(view.width / size.width, view.height / size.height) > 0.3);
});

test('a narrow view stacks the segments, two cards wide', () => {
  const { size, boxes, places } = layoutMap(many, { width: 360, height: 480 });
  assert.equal(new Set(boxes.map(box => box.x)).size, 1);
  assert.equal(new Set([...places.values()].map(place => place.x)).size, 2);
  assert.ok(360 / size.width > 0.7);
});

test('cards of one group stay together, in the order of the file', () => {
  const { places } = layoutMap(map(), { width: 360, height: 480 });
  const order = [...places].filter(([ref]) => ref.startsWith('economy')).sort(([, a], [, b]) => a.y - b.y || a.x - b.x).map(([ref]) => ref);
  assert.deepEqual(order, ['economy/income', 'economy/dry', 'economy/trade']);
});

test('arrow keys go to the nearest card in that direction', () => {
  const places = new Map([['a', { x: 0, y: 0 }], ['b', { x: 220, y: 0 }], ['c', { x: 0, y: 110 }], ['d', { x: 440, y: 110 }]]);
  assert.equal(neighbour(places, 'a', 'ArrowRight'), 'b');
  assert.equal(neighbour(places, 'a', 'ArrowDown'), 'c');
  assert.equal(neighbour(places, 'b', 'ArrowRight'), 'd');
  assert.equal(neighbour(places, 'a', 'ArrowLeft'), 'a');
});

test('large boards fit without a hundred milliseconds of layout work', () => {
  const segments = Array.from({ length: 8 }, (_, i) => ({
    id: 's' + i, mechanics: Array.from({ length: 60 }, (_, n) => mechanic('m' + n)),
  }));
  const start = performance.now();
  const result = layoutMap(segments, { width: 1200, height: 720 });
  assert.equal(result.places.size, 480);
  assert.ok(performance.now() - start < 100);
});
