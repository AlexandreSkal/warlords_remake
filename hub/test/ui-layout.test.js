import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadLayout, validateLayout } from '../server/ui-layout.js';
import { validateContent } from '../server/schema/index.js';

const read = async path => JSON.parse(await readFile(fileURLToPath(new URL(path, import.meta.url)), 'utf8'));
const layoutFile = '../../content/ui/layout.json';

function sample() {
  const region = (id, small, large) => ({
    id, name: id, boxes: { '1920x1080': large, '1280x720': small },
    contents: ['Something'], interactions: ['Click'], keys: [], wbc2: null, aoe2: null,
    compare: { current: 'None', wbc2: 'None', aoe2: 'None', why: 'Because' },
  });
  return {
    format: 'warlords-ui-layout', version: 1,
    resolutions: [{ id: '1920x1080', width: 1920, height: 1080 }, { id: '1280x720', width: 1280, height: 720 }],
    regions: [region('a', [0, 0, 100, 40], [0, 0, 200, 40]), region('b', [100, 0, 100, 40], [200, 0, 200, 40])],
    questions: [{ question: 'Q?', recommendation: 'Yes' }],
  };
}

test('a well-formed layout has no errors', () => {
  assert.deepEqual(validateLayout(sample()), []);
});

test('overlapping regions are refused at the resolution where they overlap', () => {
  const layout = sample();
  layout.regions[1].boxes['1280x720'] = [99, 0, 100, 40];
  assert.deepEqual(validateLayout(layout).map(error => error.message),
    ['a and b overlap at 1280x720']);
});

test('a region outside the screen or without a box for every resolution is refused', () => {
  const layout = sample();
  layout.regions[0].boxes['1920x1080'] = [1900, 0, 40, 40];
  delete layout.regions[1].boxes['1280x720'];
  const messages = validateLayout(layout).map(error => error.message);
  assert.ok(messages.includes('a leaves the 1920x1080 screen'), messages.join('; '));
  assert.ok(messages.includes('b has no box at 1280x720'), messages.join('; '));
});

test('regions need contents, interactions, keys and a reason; ids are unique', () => {
  const layout = sample();
  layout.regions[1].id = 'a';
  layout.regions[0].contents = [];
  delete layout.regions[0].compare.why;
  layout.regions[0].keys = 'F1';
  const fields = validateLayout(layout).map(error => error.field);
  for (const field of ['regions.1.id', 'regions.0.contents', 'regions.0.compare.why', 'regions.0.keys']) {
    assert.ok(fields.includes(field), field);
  }
});

test('the committed proposal is valid at 1920x1080 and 1280x720 and covers every required component', async () => {
  const layout = await read(layoutFile);
  assert.deepEqual(validateLayout(layout), []);
  assert.deepEqual(layout.resolutions.map(r => r.id), ['1920x1080', '1280x720']);
  const ids = layout.regions.map(region => region.id);
  for (const id of ['resource-bar', 'day-night', 'minimap', 'selection-panel', 'command-grid', 'production-queue',
    'control-groups', 'hero-panel', 'message-log', 'status-line', 'build-warning', 'idle-peasant', 'menu']) {
    assert.ok(ids.includes(id), id);
  }
  const selection = layout.regions.find(region => region.id === 'selection-panel');
  assert.deepEqual(selection.states.map(state => state.id), ['single', 'group', 'building', 'mixed']);
  assert.ok(layout.questions.length >= 3);
});

test('every WBC2 and AoE2 region the proposal cites exists in the reference notes', async () => {
  const layout = await read(layoutFile);
  const wbc2 = await read('../../reverse-engineering/notes/wbc2-ui.json');
  const aoe2 = await read('../../reverse-engineering/notes/aoe2-ui.json');
  const known = notes => new Set(notes.screens.flatMap(screen => screen.regions.map(region => screen.id + '/' + region.id)));
  const [wbc2Regions, aoe2Regions] = [known(wbc2), known(aoe2)];
  for (const region of layout.regions) {
    if (region.wbc2) assert.ok(wbc2Regions.has(region.wbc2.screen + '/' + region.wbc2.region), region.id + ' wbc2');
    if (region.aoe2) assert.ok(aoe2Regions.has(region.aoe2.screen + '/' + region.aoe2.region), region.id + ' aoe2');
  }
});

test('content validation checks ui/layout.json as a layout, not as a HUD record', async () => {
  const layout = await read(layoutFile);
  const report = validateContent({ 'ui/layout.json': layout });
  assert.deepEqual(report.errors.filter(error => error.path.startsWith('ui/')), []);
  const broken = sample();
  broken.regions[1].boxes['1920x1080'] = [150, 0, 200, 40];
  const errors = validateContent({ 'ui/layout.json': broken }).errors.filter(error => error.path.startsWith('ui/'));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /overlap/);
});

test('loadLayout returns null when the file is missing and leaves the layout out of the HUD records', async () => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  try {
    assert.equal(await loadLayout(root), null);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
  const { loadContent } = await import('../server/files.js');
  const content = await loadContent(fileURLToPath(new URL('../../content/', import.meta.url)));
  assert.ok(!content.ui.some(record => record.id === 'layout'));
});
