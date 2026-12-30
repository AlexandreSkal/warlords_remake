import assert from 'node:assert/strict';
import test from 'node:test';
import { warTable } from '../public/components/war-table.js';

// a(Humans) - b - c - d - e(Orcs) - f, and s beyond the sea from a
const place = (id, land, sea = [], owner = null) => ({ id, name: id, land, sea, owner, capital: !!owner });
const world = () => [place('a', ['b'], ['s'], 'Humans'), place('b', ['a', 'c']), place('c', ['b', 'd']), place('d', ['c', 'e']),
  place('e', ['d', 'f'], [], 'Orcs'), place('f', ['e']), place('s', [], ['a'])];
const ids = items => [...items].map(item => item.id).sort().join('');
function table(saved, random = null) {                       // null: nobody else moves
  const provinces = world();
  let kept = saved;
  const war = warTable(provinces, { load: () => kept, save: data => { kept = JSON.parse(JSON.stringify(data)); }, random });
  const at = Object.fromEntries(provinces.map(item => [item.id, item]));
  const [humans, orcs] = war.realms;
  return { war, at, humans, orcs, kept: () => kept };
}

test('at the start each race holds its capital, and the rest belongs to nobody', () => {
  const { war, at, humans, orcs } = table();
  assert.equal(ids(humans.lands), 'a');
  assert.equal(war.holder(at.e), orcs);
  assert.equal(war.holder(at.c), null);
});

test('every border of the lands can be attacked, by land and by sea, and nothing else', () => {
  const { war, at, humans } = table();
  assert.equal(ids(war.targets(humans)), 'bs');
  assert.equal(war.attack(humans, at.c), null);
  assert.deepEqual(war.attack(humans, at.b), [{ race: 'Humans', item: at.b, from: null }]);
  war.attack(humans, at.c);
  assert.equal(ids(humans.lands), 'abc');
  assert.equal(ids(war.targets(humans)), 'ds');
});

test('a province has one holder: taking it from another race moves its banner', () => {
  const { war, at, humans, orcs } = table();
  for (const id of ['b', 'c', 'd']) war.attack(humans, at[id]);
  assert.deepEqual(war.attack(humans, at.e), [{ race: 'Humans', item: at.e, from: 'Orcs' }]);
  assert.equal(orcs.lands.size, 0);
  assert.equal(ids(war.targets(orcs)), '');
  assert.equal(war.holder(at.e), humans);
});

test('after an attack the other races move too, but never into the lands of who attacked nor into a capital', () => {
  const { war, at, humans, orcs } = table(undefined, () => 0);      // 0: everybody moves, to the first province possible
  const events = war.attack(humans, at.b);
  assert.deepEqual(events.map(event => event.race), ['Humans', 'Orcs']);
  assert.equal(ids(orcs.lands), 'de');
  war.attack(humans, at.c);                                         // Orcs: c is taken now, f is left
  assert.equal(ids(orcs.lands), 'def');
  war.attack(humans, at.s);
  assert.equal(ids(orcs.lands), 'def');
  assert.equal(ids(humans.lands), 'abcs');
});

test('the race with most provinces moves more often', () => {
  const roll = value => { const t = table(undefined, () => value); t.war.attack(t.humans, t.at.b); return t.orcs.lands.size; };
  assert.equal(roll(0.9), 2);                                       // alone: 150 / 1 + 5 in 100 is certain
  const three = [...world(), place('x', ['y'], [], 'Fey'), place('y', ['x', 'z']), place('z', ['y'])];
  const war = warTable(three, { load: () => ({ Humans: ['a'], Orcs: ['e'], Fey: ['x', 'y'] }), save() {}, random: () => 0.9 });
  war.attack(war.realms[0], three[1]);
  assert.equal(war.realms.find(realm => realm.race === 'Fey').lands.size, 3);
  assert.equal(war.realms.find(realm => realm.race === 'Orcs').lands.size, 1);     // 150 / 2 + 5 = 80 in 100
});

test('the table is remembered, undone turn by turn and started again; a broken memory is ignored', () => {
  const first = table(undefined, () => 0);
  assert.equal(first.war.undo(), false);
  first.war.attack(first.humans, first.at.b);
  const again = table(first.kept());
  assert.equal(ids(again.humans.lands), 'ab');
  assert.equal(ids(again.orcs.lands), 'de');
  first.war.undo();                                                 // the moves of the others too
  assert.equal(ids(first.orcs.lands), 'e');
  again.war.home();
  assert.equal(ids(again.humans.lands), 'a');
  assert.equal(again.war.undo(), true);
  assert.equal(ids(again.humans.lands), 'ab');
  for (const broken of [null, 5, {}, { Humans: ['zz'], Orcs: ['e'] }, { Humans: ['a', 'e'], Orcs: ['e'] }, { Humans: 'a', Orcs: [] }])
    assert.equal(ids(table(broken).humans.lands), 'a');
});
