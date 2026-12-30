import assert from 'node:assert/strict';
import test from 'node:test';
import { warTable } from '../public/components/war-table.js';

// a(Humans) - b - c - d - e(Orcs), and s beyond the sea from a
const place = (id, land, sea = [], owner = null) => ({ id, name: id, land, sea, owner, capital: !!owner });
const world = () => [place('a', ['b'], ['s'], 'Humans'), place('b', ['a', 'c']), place('c', ['b', 'd']), place('d', ['c', 'e']),
  place('e', ['d'], [], 'Orcs'), place('s', [], ['a'])];
const ids = items => [...items].map(item => item.id).sort().join('');
function table(saved) {
  const provinces = world();
  let kept = saved;
  const war = warTable(provinces, { load: () => kept, save: data => { kept = JSON.parse(JSON.stringify(data)); } });
  const at = Object.fromEntries(provinces.map(item => [item.id, item]));
  const [humans, orcs] = war.troops;
  return { war, at, humans, orcs, kept: () => kept };
}

test('every border of the lands can be attacked, wherever the troop stands, and what is taken stays taken', () => {
  const { war, at, humans } = table();
  assert.equal(ids(war.targets(humans)), 'bs');
  assert.equal(war.move(humans, at.c), false);
  war.move(humans, at.b);
  war.move(humans, at.c);
  assert.equal(humans.at.id, 'c');
  assert.equal(ids(humans.lands), 'abc');
  assert.equal(ids(war.targets(humans)), 'ds');                    // s borders on a, two provinces behind the troop
  assert.equal(war.move(humans, at.s), true);
  assert.equal(ids(humans.lands), 'abcs');
});

test('inside its lands the troop goes anywhere in one move and takes nothing', () => {
  const { war, at, humans } = table();
  for (const id of ['b', 'c', 'a']) assert.equal(war.move(humans, at[id]), true);
  assert.equal(humans.at.id, 'a');
  assert.equal(ids(humans.lands), 'abc');
  assert.equal(ids(war.reach(humans)), 'bcds');
});

test('distance counts from the nearest border, not from the troop', () => {
  const { war, at, humans } = table();
  war.move(humans, at.b);
  war.move(humans, at.a);
  assert.equal(war.steps(humans).get(at.c), 1);
  assert.equal(war.steps(humans).get(at.d), 2);
  assert.equal(war.steps(humans).get(at.a), 0);
});

test('a province has one owner: who loses the one it stands on falls back, and without lands it is out', () => {
  const { war, at, humans, orcs } = table();
  war.move(orcs, at.d);
  war.move(humans, at.b);
  war.move(humans, at.c);
  war.move(humans, at.d);
  assert.equal(orcs.at.id, 'e');
  assert.equal(ids(orcs.lands), 'e');
  assert.equal(war.holder(at.d), humans);
  war.move(humans, at.e);
  assert.equal(orcs.at, null);
  assert.equal(ids(war.reach(orcs)), '');
  war.undo();
  assert.equal(orcs.at.id, 'e');
  assert.equal(humans.at.id, 'd');
});

test('the table is remembered, undone move by move and started again; a broken memory is ignored', () => {
  const first = table();
  assert.equal(first.war.undo(), false);
  first.war.move(first.humans, first.at.b);
  const again = table(first.kept());
  assert.equal(again.humans.at.id, 'b');
  assert.equal(ids(again.humans.lands), 'ab');
  again.war.home();
  assert.equal(ids(again.humans.lands), 'a');
  assert.equal(again.war.undo(), true);                            // also a new start can be undone
  assert.equal(ids(again.humans.lands), 'ab');
  for (const broken of [null, 5, {}, { Humans: { at: 'zz', lands: ['a'] } }, { Humans: { at: 'a', lands: ['a', 'e'] }, Orcs: { at: 'e', lands: ['e'] } }])
    assert.equal(ids(table(broken).humans.lands), 'a');
});
