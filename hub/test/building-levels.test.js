// A building with levels: a flow for each level, and runs that take several (T372).
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { acceptedBy, buildPrompt, levelFlows } from '../server/art-flow.js';
import { levelOf, levelsOf } from '../public/building-levels.js';

const standard = JSON.parse(await readFile(new URL('../../content/art/building-standard.json', import.meta.url), 'utf8'));
let clock = 0;
const version = (id = 'v001', extra = {}) => ({ id, created: new Date(1e12 + (clock += 1000)).toISOString(), files: [], ...extra });
const slot = (approved = 'v001', versions = [version()]) => ({ approved, status: approved ? 'approved' : 'review', requests: [], versions });
const building = (unitId, slots = {}) => ({ race: 'dwarves', unit: 'hall', name: 'Hall', kind: 'building', unitId, slots });
const levelOne = (upTo = 'animation') => {
  const slots = { 'concept/option-a': slot(), 'concept/character': slot() };
  const more = { views: ['views/body', 'concept/stage-1', 'concept/stage-2', 'views/stage-1', 'views/stage-2'],
    model: ['model/body', 'model/light', 'model/stage-1', 'model/stage-2'], animation: ['animation/construction'] };
  for (const [stage, keys] of Object.entries(more)) {
    if (upTo === 'concept') break;
    for (const key of keys) slots[key] = slot();
    if (stage === upTo) break;
  }
  return slots;
};
const flowAt = (art, level) => levelFlows(standard, art).levels.find(entry => entry.level === level);

test('the level of a slot is in its name', () => {
  for (const [key, level] of [['concept/level-2', 2], ['model/level-3-light', 3], ['animation/level-12-upgrade', 12],
    ['concept/character', 1], ['concept/levels', 1], ['views/body', 1], ['concept/level-2b', 1]]) assert.equal(levelOf(key), level, key);
});

test('only buildings of the list have levels', () => {
  assert.deepEqual([levelsOf(standard, building('bkd0')).kind, levelsOf(standard, building('bkd0')).count], ['upgrade', 5]);
  assert.deepEqual([levelsOf(standard, building('brg0')).kind, levelsOf(standard, building('brg0')).count], ['size', 3]);
  assert.equal(levelsOf(standard, building('baar')), null);
  assert.equal(levelsOf(standard, { ...building('bkd0'), kind: undefined }), null, 'a unit');
  assert.equal(levelFlows(standard, building('baar')).levels, undefined);
});

test('a finished level 1 opens the concept of all the others', () => {
  const art = building('bkd0', levelOne());
  assert.equal(levelFlows(standard, art).action.stage, 'game');
  const second = flowAt(art, 2);
  assert.deepEqual(second.stages.map(stage => stage.id), ['concept', 'views', 'model', 'animation', 'game']);
  assert.equal(second.action.label, 'Make the concept');
  assert.equal(second.action.wait, undefined);
  assert.deepEqual(second.action.along.map(entry => entry.level), [3, 4, 5]);
  assert.match(flowAt(art, 3).action.wait, /Level 2 needs its approved concept first/);
});

test('levels wait for the concept of level 1, unless they go with it', () => {
  const art = building('bkd0', { 'concept/option-a': slot() });
  const first = levelFlows(standard, art);
  assert.equal(first.action.type, 'pick');
  assert.deepEqual(first.action.along.map(entry => entry.level), [2, 3, 4, 5]);
  assert.match(flowAt(art, 2).action.wait, /Level 1 needs its approved concept first/);
  assert.deepEqual(levelFlows(standard, building('bkd0')).action.along, [], 'the options are of level 1 only');
});

test('concepts of several levels are approved together, each with the version on the screen', () => {
  const art = building('bkd0', { 'concept/option-a': slot(), 'concept/character': slot(null) });
  for (const level of [2, 3]) art.slots['concept/level-' + level] = slot(null);
  const { action } = levelFlows(standard, art);
  assert.equal(action.type, 'approve');
  assert.deepEqual(action.along, [2, 3].map(level => ({ level, type: 'approve', key: 'concept/level-' + level, version: 'v001' })));
});

test('an upgraded level never gets ahead of the one below, and its animation needs both models', () => {
  const art = building('bae0', levelOne('concept'));
  art.slots['concept/level-2'] = slot();
  assert.match(flowAt(art, 2).action.wait, /Level 1 needs its four sides first/);
  art.slots['concept/level-3'] = slot();
  Object.assign(art.slots, levelOne('model'));
  for (const level of [2, 3]) art.slots['concept/level-' + level] = slot();
  assert.equal(flowAt(art, 2).action.stage, 'views');
  assert.match(flowAt(art, 3).action.wait, /Level 2 needs its four sides first/);
  for (const key of ['views/level-2', 'model/level-2', 'model/level-2-light']) art.slots[key] = slot();
  assert.equal(flowAt(art, 2).action.label, 'Approve and make the upgrade animation');
  assert.equal(flowAt(art, 2).action.wait, undefined, 'the construction of level 1 is not needed');
  assert.equal(flowAt(art, 3).action.wait, undefined);
  art.slots['animation/level-2-upgrade'] = slot(null);
  assert.equal(flowAt(art, 2).action.label, 'Approve and add it to Unreal');
  assert.match(flowAt(art, 2).action.wait, /Level 1 needs its approval in the game first/);
});

test('a level ends when the owner approves it in the game', () => {
  const art = building('brg0', levelOne());
  for (const key of ['concept/level-2', 'views/level-2', 'concept/level-2-stage-1', 'concept/level-2-stage-2', 'views/level-2-stage-1', 'views/level-2-stage-2',
    'model/level-2', 'model/level-2-light', 'model/level-2-stage-1', 'model/level-2-stage-2', 'animation/level-2-construction']) art.slots[key] = slot();
  assert.deepEqual([flowAt(art, 2).action.type, flowAt(art, 2).action.stage, flowAt(art, 2).action.wait], ['launch', 'game', undefined]);
  art.slots['model/level-2-assembled'] = slot(null, [version('v001', { files: [{ name: 'in-game.png', kind: 'image' }] })]);
  assert.deepEqual([flowAt(art, 2).action.type, flowAt(art, 2).action.key], ['finish', 'model/level-2-assembled']);
  assert.equal(levelFlows(standard, art).action.type, 'launch', 'level 1 is not in the game');
  art.slots['model/level-2-assembled'].approved = 'v001';
  art.slots['model/level-2-assembled'].status = 'approved';
  assert.equal(flowAt(art, 2).action.type, 'end');
});

test('a mine has no upgrade: each level has its own ruin and return, and waits only for the look of level 1', () => {
  const art = building('brg0', levelOne('concept'));
  art.slots['concept/level-3'] = slot();
  const third = flowAt(art, 3);
  assert.equal(third.action.stage, 'views');
  assert.equal(third.action.wait, undefined);
  art.slots['views/level-3'] = slot();
  assert.equal(flowAt(art, 3).action.stage, 'views', 'the ruin and half restored are missing');
});

test('a new concept of level 1 sends the levels back to theirs', () => {
  const art = building('bkd0', levelOne());
  art.slots['concept/level-2'] = slot();
  assert.equal(flowAt(art, 2).action.stage, 'views');
  art.slots['concept/character'] = slot('v002', [version(), version('v002')]);
  assert.deepEqual([flowAt(art, 2).action.type, flowAt(art, 2).action.stage], ['launch', 'concept']);
  art.slots['concept/level-2'].versions[0].sources = ['concept/character@v002'];
  assert.equal(flowAt(art, 2).action.stage, 'views', 'linked: it still fits');
});

test('going on accepts only what is of that level', () => {
  const art = building('bkd0', { 'views/body': slot(null), 'concept/stage-1': slot(null), 'views/level-2': slot(null),
    'concept/level-2': slot(null), 'model/level-2-light': slot(null), 'model/level-2-assembled': slot(null) });
  const keys = (stage, level) => acceptedBy(stage, art, level).map(entry => entry.key);
  assert.deepEqual(keys('views'), ['views/body', 'concept/stage-1']);
  assert.deepEqual(keys('views', 2), ['views/level-2']);
  assert.deepEqual(keys('model', 2), ['model/level-2-light']);
});

test('the orders say which levels, in which slots and how they change', () => {
  const citadel = building('bkd0');
  const levels = levelsOf(standard, citadel);
  const two = buildPrompt(citadel, { stage: 'animation', level: 2, levels });
  assert.match(two, /^Hall \(dwarves\), level 2: make the upgrade animation/);
  assert.match(two, /`animation\/level-2-upgrade`/);
  assert.match(two, /never built from nothing/);
  assert.match(two, /step dwarves hall --level 2/);
  assert.doesNotMatch(two, /`animation\/construction`|level-3/);
  const many = buildPrompt(citadel, { stage: 'concept', level: 2, along: [3, 4], levels });
  assert.match(many, /levels 2, 3 and 4/);
  assert.match(many, /BKD1.*BKD2.*BKD3/);
  assert.match(many, /`concept\/level-4`/);
  const together = buildPrompt(citadel, { stage: 'views', level: 1, along: [2], levels });
  assert.match(together, /`views\/stage-1`/);
  assert.match(together, /`views\/level-2`/);
  const mine = buildPrompt({ ...building('brg0'), race: 'common' }, { stage: 'views', level: 3, levels: levelsOf(standard, building('brg0')) });
  assert.match(mine, /`concept\/level-3-stage-1`/);
  assert.doesNotMatch(mine, /upgrade animation|never built from nothing/);
  assert.match(buildPrompt(citadel, { stage: 'options', levels }), /grows to 5 levels/);
  assert.match(buildPrompt(citadel, { slot: 'model/level-3-light', note: 'x', level: 3, levels }), /level 3 of 5/);
  const game = buildPrompt(citadel, { stage: 'game', level: 2, levels });
  assert.match(game, /WarBuildingLook/);
  assert.match(game, /`model\/level-n-assembled`/);
  assert.doesNotMatch(game, /`model\/assembled`/);
  assert.match(buildPrompt(building('baar'), { slot: 'concept/level-2', note: 'x', level: 2 }), /new version of concept\/level-2/);
  assert.doesNotMatch(buildPrompt(building('baar'), { stage: 'options' }), /levels to|undefined/);
});
