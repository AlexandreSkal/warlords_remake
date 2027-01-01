import assert from 'node:assert/strict';
import test from 'node:test';
import { loops, motionClips, motionUrl, pairOf, phaseAt, rateOf, roundAt } from '../public/motion.js';

const version = (id, { glb = true, result = 'pass', clip } = {}) => ({ id, verdict: { result }, tool: clip ? { clip } : null,
  files: [{ name: 'x-sheet.png', kind: 'image' }, ...(glb ? [{ name: 'Walk.glb', kind: 'model' }] : [])] });
const art = { race: 'orcs', unit: 'giant', slots: {
  'model/light': { approved: null, versions: [version('v001')] },
  'animation/walk': { approved: 'v001', versions: [version('v001'), version('v002'), version('v003', { clip: { seconds: 0.96, stride: 2.1 } })] },
  'animation/attack': { approved: null, versions: [version('v001'), version('v002', { clip: { seconds: 1.1 } })] },
  'animation/idle': { approved: null, versions: [version('v001', { glb: false })] } } };

test('only clips with a 3D model can be played, newest version last', () => {
  assert.deepEqual(motionClips(art).map(clip => [clip.name, clip.versions.map(entry => entry.id)]),
    [['attack', ['v001', 'v002']], ['walk', ['v001', 'v002', 'v003']]]);
});

test('before is the approved version, or the one before the newest', () => {
  const [attack, walk] = motionClips(art);
  assert.deepEqual(pairOf(walk), { before: 'v001', after: 'v003' });
  assert.deepEqual(pairOf(attack), { before: 'v001', after: 'v002' });
  assert.deepEqual(pairOf(walk, { before: 'v002', after: 'v009' }), { before: 'v002', after: 'v003' });
  assert.deepEqual(pairOf({ versions: [version('v001')], approved: 'v001' }), { before: 'v001', after: 'v001' });
});

test('a clip plays as long as in the match; an older blow takes the time of the newest', () => {
  const [attack, walk] = motionClips(art);
  assert.equal(rateOf(attack, 'v002', 2.2), 2);
  assert.equal(rateOf(attack, 'v001', 2.2), 2);
  assert.equal(rateOf(walk, 'v001', 1.5), 1); // a walk of its own pace
  assert.equal(rateOf(walk, 'v003', 0.96), 1);
});

test('a blow waits a moment before the next one, a walk goes on', () => {
  assert.equal(phaseAt(2.5, 1, true), 0.5);
  assert.equal(phaseAt(1.2, 1, false), 1);
  assert.ok(Math.abs(phaseAt(1.7, 1, false) - 0.1) < 1e-9);
});

test('the dust of a blow goes on in the pause after it', () => {
  assert.ok(Math.abs(roundAt(1.4, 1) - 1.4) < 1e-9);
  assert.ok(Math.abs(roundAt(1.7, 1) - 0.1) < 1e-9);
});

test('a second blow is a blow too', () => {
  assert.deepEqual(['attack', 'attack-back', 'death', 'walk'].map(loops), [false, false, false, true]);
});

test('the address keeps clip and versions', () => {
  assert.equal(motionUrl(art), '/production/art/orcs/giant/motion');
  assert.equal(motionUrl(art, { clip: 'walk', before: 'v001', after: 'v003' }), '/production/art/orcs/giant/motion?clip=walk&before=v001&after=v003');
});
