// Units that take over buildings need an animation for it (T608).
import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { buildPrompt, levelFlows } from '../server/art-flow.js';
import { approvedStep, stepProgress } from '../server/art-steps.js';
import { loadUnitStandard } from '../server/unit-standard.js';

const content = fileURLToPath(new URL('../../content', import.meta.url));
const real = await loadUnitStandard(content);
const art = (unit, extra = {}) => ({ race: 'dwarves', unit, name: unit, slots: {}, ...extra });
const animation = (standard, item) => stepProgress(standard, item).steps.find(step => step.id === 'animation');
const asks = item => animation(real, item).missing.includes('animation/convert: not made yet');

test('every hero and general of WBC2 is asked for the animation, by any of its names', () => {
  const wbc2 = ['aagx', 'abgx', 'adgx', 'aegx', 'afgx', 'ahgb', 'ahgr', 'ahgw', 'akgx', 'amgx', 'aogx', 'augx', 'avgx', 'awgx', 'aaph',
    'aahx', 'abhx', 'adhx', 'aehx', 'afhx', 'ahhx', 'akhx', 'amhx', 'aohx', 'auhx', 'avhx', 'awhx'];
  for (const code of wbc2) {
    assert.ok(asks(art(code)), code);
    assert.ok(asks(art('something', { unitId: code })), 'linked to ' + code);
  }
  for (const id of ['dwarf-lord', 'phoenix', 'vampire', 'white-mage', 'human-hero']) assert.ok(asks(art(id)), id);
});

test('so is a hero WBC2 does not have, and every body of a hero', () => {
  assert.ok(asks(art('dwarf-hero-axe-woman')));
  assert.ok(asks(art('fey-hero', { race: 'fey' })));
});

test('nobody else is', () => {
  for (const id of ['dwarf-infantry', 'peasant', 'adsx', 'athx', 'citadel']) assert.ok(!asks(art(id)), id);
  assert.ok(!asks(art('hero-portraits', { kind: 'screen' })), 'a page of pictures is not a unit');
});

test('a body listed in the style of its race counts whatever its name, and a broken style stops nothing', async t => {
  const folder = await mkdtemp(join(tmpdir(), 'warlords-convert-'));
  t.after(() => rm(folder, { recursive: true, force: true }));
  await mkdir(join(folder, 'art/orcs'), { recursive: true });
  await mkdir(join(folder, 'art/elves'), { recursive: true });
  await writeFile(join(folder, 'art/unit-standard.json'), await readFile(join(content, 'art/unit-standard.json')));
  await writeFile(join(folder, 'art/orcs/style.json'), JSON.stringify({ heroBodies: [{ id: 'chief', art: 'old-chief' }] }));
  await writeFile(join(folder, 'art/elves/style.json'), '{ broken');
  const standard = await loadUnitStandard(folder);
  const missing = item => animation(standard, item).missing.includes('animation/convert: not made yet');
  assert.ok(missing(art('old-chief', { race: 'orcs' })));
  assert.ok(!missing(art('old-chief')), 'of that race only');
});

const approved = (created = '2026-01-02T00:00:00Z') => ({ status: 'approved', approved: 'v001', requests: [], versions: [{ id: 'v001', created, files: [], verdict: null }] });
const clips = names => Object.fromEntries(names.map(name => ['animation/' + name, approved()]));

test('a unit whose animation was done before goes back to it until the clip is there', () => {
  const marks = Object.fromEntries(real.steps.map(step => [step.id, { done: '2026-01-03T00:00:00Z', by: 'claude', ...(step.id === 'options' || step.id === 'concept' ? {} : { concept: 'v001' }) }]));
  const slots = { 'concept/character': approved('2026-01-01T00:00:00Z'), ...Object.fromEntries(['concept/body', 'views/body', 'model/body', 'model/light', 'rig/body', 'model/assembled'].map(key => [key, approved()])), ...clips(['idle', 'walk', 'attack', 'death']) };
  const lord = art('dwarf-lord', { slots, steps: marks });
  assert.equal(animation(real, lord).state, 'redo');
  assert.equal(levelFlows(real, lord).action.stage, 'animation');
  assert.equal(animation(real, art('dwarf-infantry', { slots, steps: marks })).state, 'done');
  const made = { ...lord, slots: { ...slots, ...clips(['convert']) } };
  assert.equal(animation(real, made).state, 'done');
});

test('approving the clips completes the step only of those who need no more', () => {
  const slots = clips(['idle', 'walk', 'attack', 'death']);
  assert.ok(approvedStep(real, art('dwarf-infantry', { slots }), 'animation'));
  assert.ok(!approvedStep(real, art('dwarf-lord', { slots }), 'animation'));
});

test('the steps and every order of the Hub say it from the start', () => {
  assert.match(stepProgress(real, art('dwarf-lord')).converting, /sheet `c`/);
  assert.equal(stepProgress(real, art('dwarf-infantry')).converting, undefined);
  const { converting } = stepProgress(real, art('dwarf-lord'));
  for (const stage of ['options', 'concept', 'views', 'model', 'rig', 'animation', 'game']) {
    assert.match(buildPrompt(art('dwarf-lord'), { stage, converting }), /animation\/convert/, stage);
    assert.doesNotMatch(buildPrompt(art('dwarf-infantry'), { stage }), /animation\/convert/, stage);
  }
  assert.match(buildPrompt(art('dwarf-lord'), { stage: 'animation', converting }), /make only what is missing/);
  assert.match(buildPrompt(art('dwarf-lord'), { slot: 'animation/convert', note: 'x', converting }), /sheet `c`/);
  assert.doesNotMatch(buildPrompt(art('dwarf-lord'), { slot: 'voice/lines', note: 'x', converting }), /sheet `c`/);
});
