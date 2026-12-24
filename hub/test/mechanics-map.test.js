import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadMechanicsMap } from '../server/mechanics-map.js';
import { validateContentDirectory } from '../server/schema/read-content.js';

const cli = fileURLToPath(new URL('../server/schema/cli.js', import.meta.url));
const wbc2 = { rule: 'A mine gives 1 per second.', source: 'manual p. 12', certainty: 'confirmed' };
const income = { id: 'mine-income', name: 'Mine income', origin: 'wbc2', decision: 'same', wbc2,
  firstPlayable: true, unreal: { state: 'none' } };
const segment = (id, mechanics, extra = {}) => ({ format: 'warlords-mechanics-map', version: 1, segment: id,
  name: id, summary: 'One sentence.', mechanics, ...extra });

async function contentRoot(t, files) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-map-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  for (const [path, value] of Object.entries(files)) {
    await mkdir(dirname(join(root, path)), { recursive: true });
    await writeFile(join(root, path), typeof value === 'string' ? value : JSON.stringify(value));
  }
  return root;
}
function run(root, ...files) {
  const { status, stdout, stderr } = spawnSync(process.execPath, [cli, ...files],
    { cwd: root, env: { ...process.env, HUB_CONTENT_DIR: root }, encoding: 'utf8' });
  assert.equal(stderr, '');
  return { status, ...JSON.parse(stdout) };
}

test('the CLI accepts a whole segment file', async t => {
  const root = await contentRoot(t, {
    'mechanics/conversion.json': '{}',
    'mechanics-map/economy.json': segment('economy', [
      { ...income, group: 'Mines', values: 'mechanics/conversion', links: ['economy/dry-mine'], unreal: { state: 'partial', note: 'Counts only' } },
      { id: 'dry-mine', name: 'Dry mine', origin: 'own', decision: 'own', ours: { rule: 'Pays 25%.', decided: 'T248, 7' }, firstPlayable: true, unreal: { state: 'done' } },
      { id: 'trade', name: 'Trade', origin: 'aoe2', decision: 'open', question: { text: 'Do we trade?', recommendation: 'No.' }, firstPlayable: false, unreal: { state: 'none' } },
    ]),
  });
  assert.deepEqual(run(root, 'mechanics-map/economy.json'), { status: 0, errors: [], warnings: [], validatedFiles: 1 });
});

test('a broken mechanic is refused by name', async t => {
  const root = await contentRoot(t, { 'mechanics-map/economy.json': segment('economy', [
    { ...income, decision: 'maybe', unreal: { state: 'soon' }, colour: 'red' },
    { ...income, name: 'Second' },
    { ...income, id: 'a', name: 'A', decision: 'changed' },
    { ...income, id: 'b', name: 'B', decision: 'open' },
    { ...income, id: 'c', name: 'C', question: { text: 'Why?', recommendation: 'Yes.' } },
    { ...income, id: 'd', name: 'D', wbc2: undefined },
  ]) });
  const { status, errors } = run(root, 'mechanics-map/economy.json');
  assert.equal(status, 1);
  const at = field => 'mechanics-map/economy.json#mechanics.' + field;
  assert.deepEqual(errors, [
    { path: at('0.decision'), message: 'Mine income: Use one of same, changed, own, unused, later, open' },
    { path: at('0.unreal.state'), message: 'Mine income: Use one of none, partial, done' },
    { path: at('0.colour'), message: 'Mine income: Unknown field' },
    { path: at('1.id'), message: 'Second: Repeated id mine-income' },
    { path: at('2.ours'), message: 'A: Required when the decision is changed' },
    { path: at('3.question'), message: 'B: Required when the decision is open' },
    { path: at('4.question'), message: 'C: Only for the decision open' },
    { path: at('5.wbc2'), message: 'D: Required when the origin is wbc2' },
  ]);
});

test('links and values must lead somewhere; a segment not written yet is only a warning', async t => {
  const root = await contentRoot(t, {
    'mechanics-map/economy.json': segment('economy', [{ ...income, values: 'mechanics/ghost',
      links: ['match/army-limit', 'match/ghost', 'vision/fog', 'cooking/soup', 'economy/mine-income', 'army'] }]),
    'mechanics-map/match.json': segment('match', [{ ...income, id: 'army-limit', name: 'Army limit' }]),
  });
  const { errors, warnings, validatedFiles } = run(root, 'mechanics-map/economy.json');
  const at = field => 'mechanics-map/economy.json#mechanics.0.' + field;
  assert.equal(validatedFiles, 1);
  assert.deepEqual(errors, [
    { path: at('links.1'), message: 'Mine income: No mechanic match/ghost' },
    { path: at('links.3'), message: 'Mine income: No segment cooking' },
    { path: at('links.4'), message: 'Mine income: Links to itself' },
    { path: at('links.5'), message: 'Mine income: Expected segment/id' },
    { path: at('values'), message: 'Mine income: No file mechanics/ghost' },
  ]);
  assert.deepEqual(warnings, [{ path: at('links.2'), message: 'Mine income: The segment vision is not written yet' }]);
});

test('the file must be named after a known segment, and the whole folder is checked', async t => {
  const root = await contentRoot(t, {
    'mechanics-map/README.md': '# Not checked',
    'mechanics-map/economy.json': segment('match', []),
    'mechanics-map/cooking.json': segment('cooking', []),
    'mechanics-map/magic.json': '{',
    'mechanics-map/combat.json': { ...segment('combat', []), version: 2 },
    'mechanics-map/vision.json': [],
  });
  const report = await validateContentDirectory(root);
  assert.deepEqual(report.errors.sort((a, b) => a.path.localeCompare(b.path)), [
    { path: 'mechanics-map/combat.json#version', message: 'Unsupported version 2 of warlords-mechanics-map' },
    { path: 'mechanics-map/cooking.json#segment', message: 'Use one of economy, match, construction, production, combat, control, terrain, vision, weather, attributes, heroes, magic, neutral' },
    { path: 'mechanics-map/economy.json#segment', message: 'Must match the file name (economy)' },
    { path: 'mechanics-map/magic.json', message: 'Invalid JSON' },
    { path: 'mechanics-map/vision.json', message: 'Expected an object' },
  ]);
  assert.deepEqual(report.warnings.filter(({ path }) => path.startsWith('mechanics-map')), []);
  assert.deepEqual(run(root, 'mechanics-map/magic.json').errors, [{ path: 'mechanics-map/magic.json', message: 'Invalid JSON' }]);
});

test('the page data keeps what can be drawn and names every problem', async t => {
  const root = await contentRoot(t, {
    'mechanics-map/match.json': '{',
    'mechanics-map/vision.json': [],
    'mechanics-map/economy.json': segment('economy', [
      { ...income, links: ['match/x', 7] }, { ...income, id: 'odd', name: 'Odd', decision: 'maybe' }, income, 'text',
      { ...income, id: 'trade', name: 'Trade', decision: 'open' },
    ], { name: 'Economy' }),
  });
  const { segments, missing, problems } = await loadMechanicsMap(root);
  assert.deepEqual(segments.map(({ id, name, mechanics }) => [id, name, mechanics.map(entry => entry.id)]),
    [['economy', 'Economy', ['mine-income', 'trade']]]);
  assert.deepEqual(segments[0].mechanics[0].links, ['match/x']);
  assert.equal(missing.length, 10); // match and vision have a file, though a broken one
  const messages = problems.map(({ path, message }) => path.split('#')[0] + ' ' + message);
  for (const expected of ['mechanics-map/match.json Invalid JSON', 'mechanics-map/vision.json Expected an object',
    'mechanics-map/economy.json Trade: Required when the decision is open']) assert.ok(messages.includes(expected), expected);
  assert.ok(messages.some(message => message.includes('Odd: Use one of')));
});

test('without a folder every segment is missing', async t => {
  const { segments, missing, problems } = await loadMechanicsMap(await contentRoot(t, {}));
  assert.deepEqual([segments, missing.length, problems], [[], 13, []]);
});
