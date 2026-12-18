import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { validateContentDirectory } from '../server/schema/read-content.js';

const cli = fileURLToPath(new URL('../server/schema/cli.js', import.meta.url));
const mechanic = {
  format: 'warlords-mechanic', version: 1, id: 'conversion', name: 'Conversion',
  status: 'accepted', summary: 'Heroes convert mines within a radius.',
};

async function contentRoot(t, files) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-editable-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  for (const [path, value] of Object.entries(files)) {
    await mkdir(dirname(join(root, path)), { recursive: true });
    await writeFile(join(root, path), typeof value === 'string' ? value : JSON.stringify(value));
  }
  return root;
}

const run = (root, ...files) => spawnSync(process.execPath, [cli, ...files], {
  cwd: root, env: { ...process.env, HUB_CONTENT_DIR: root }, encoding: 'utf8',
});

test('the CLI validates single editable files for agents', async t => {
  const root = await contentRoot(t, {
    'mechanics/conversion.json': mechanic,
    'mechanics/future.json': { ...mechanic, id: 'future', version: 9 },
    'mechanics/broken.json': '{',
    'races/humans/race.json': { name: 'Humans' },
  });
  const valid = run(root, 'mechanics/conversion.json');
  assert.equal(valid.status, 0, valid.stdout + valid.stderr);
  assert.deepEqual(JSON.parse(valid.stdout), { errors: [], warnings: [], validatedFiles: 1 });

  const invalid = run(root, join(root, 'mechanics/future.json'), 'mechanics/broken.json', 'races/humans/race.json');
  assert.equal(invalid.status, 1);
  assert.deepEqual(JSON.parse(invalid.stdout).errors, [
    { path: 'mechanics/future.json#version', message: 'Unsupported version 9 of warlords-mechanic' },
    { path: 'mechanics/broken.json', message: 'Invalid JSON' },
    { path: 'races/humans/race.json', message: 'This path cannot be edited from the Hub' },
  ]);
  const outside = run(root, '../elsewhere.json');
  assert.equal(outside.status, 1);
  assert.match(JSON.parse(outside.stdout).errors[0].message, /outside the content folder/);
});

test('the content directory report includes balance, mechanics and attributes files', async t => {
  const root = await contentRoot(t, {
    'mechanics/conversion.json': mechanic,
    'attributes/command.json': { format: 'warlords-attribute', version: 1, id: 'command', name: 'Command',
      kind: 'hero-skill', summary: 'Raises the conversion radius.', surprise: true },
    'balance/units/knight.json': { format: 'warlords-balance-unit', version: 1, id: 'knight' },
  });
  const report = await validateContentDirectory(root);
  assert.equal(report.validatedFiles, 3);
  assert.deepEqual(report.warnings.filter(warning => !warning.path.startsWith('[')), []);
  assert.deepEqual(report.errors, [
    { path: 'attributes/command.json#surprise', message: 'Unknown field' },
    ...['name', 'race', 'stats', 'damageType'].map(field =>
      ({ path: 'balance/units/knight.json#' + field, message: 'Required' })),
  ]);
});

test('rules and attributes that name an unknown mechanic fail the CLI and the folder report', async t => {
  const sheet = { format: 'warlords-balance-unit', version: 1, id: 'pikeman', name: 'Pikeman', race: 'humans',
    stats: { hits: 40, combat: 7, damage: 10, speed: 9 }, damageType: 'piercing',
    rules: [{ mechanic: 'conversion' }, { mechanic: 'teleport', params: { range: 3 } }] };
  const root = await contentRoot(t, {
    'mechanics/conversion.json': mechanic,
    'balance/units/pikeman.json': sheet,
    'attributes/command.json': { format: 'warlords-attribute', version: 1, id: 'command', name: 'Command',
      kind: 'hero-skill', summary: 'Raises the conversion radius.', mechanics: ['conversion', 'morale-aura'] },
  });
  const single = run(root, 'balance/units/pikeman.json');
  assert.equal(single.status, 1);
  assert.deepEqual(JSON.parse(single.stdout).errors,
    [{ path: 'balance/units/pikeman.json#rules.1.mechanic', message: 'Unknown mechanic teleport' }]);
  const report = await validateContentDirectory(root);
  assert.deepEqual(report.errors, [
    { path: 'attributes/command.json#mechanics.1', message: 'Unknown mechanic morale-aura' },
    { path: 'balance/units/pikeman.json#rules.1.mechanic', message: 'Unknown mechanic teleport' },
  ]);
});
