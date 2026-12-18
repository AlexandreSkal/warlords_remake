import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import { mkdir, mkdtemp, readdir, readFile, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const sha256 = text => createHash('sha256').update(text).digest('hex');
const mechanic = {
  format: 'warlords-mechanic', version: 1, id: 'conversion', name: 'Conversion',
  status: 'proposed', summary: 'Heroes convert mines within a radius.',
};
const original = JSON.stringify(mechanic, null, 2) + '\n';

async function startHub(t, env = {}) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-save-'));
  const content = join(root, 'content');
  const backups = join(root, 'backups');
  await mkdir(join(content, 'mechanics'), { recursive: true });
  await mkdir(join(content, 'races', 'humans'), { recursive: true });
  await mkdir(join(root, 'outside'));
  await writeFile(join(content, 'mechanics', 'conversion.json'), original);
  await writeFile(join(content, 'races', 'humans', 'race.json'), '{"name":"Humans"}');
  const server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
    env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0', HUB_CONTENT_DIR: content, HUB_BACKUP_DIR: backups, ...env },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const lines = createInterface({ input: server.stdout });
  t.after(async () => {
    lines.close();
    if (server.exitCode === null) {
      const exited = once(server, 'exit');
      server.kill();
      await exited;
    }
    await rm(root, { recursive: true, force: true });
  });
  const [line] = await once(lines, 'line', { signal: AbortSignal.timeout(5_000) });
  const base = 'http://127.0.0.1:' + /:(\d+)$/.exec(line)[1];
  const save = (input, headers = {}) => fetch(base + '/api/content-file', {
    method: 'POST', headers: { 'Content-Type': 'application/json', ...headers },
    body: typeof input === 'string' ? input : JSON.stringify(input),
  });
  return { root, content, backups, base, save };
}

test('reading an editable file returns its document and sha256', async t => {
  const { base } = await startHub(t);
  const response = await fetch(base + '/api/content-file?path=mechanics/conversion.json');
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), {
    path: 'mechanics/conversion.json', sha256: sha256(original), document: mechanic, errors: [],
  });
  assert.equal((await fetch(base + '/api/content-file?path=mechanics/missing.json')).status, 404);
  assert.equal((await fetch(base + '/api/content-file?path=races/humans/race.json')).status, 400);
  const list = await (await fetch(base + '/api/content-files?folder=mechanics')).json();
  assert.deepEqual(list, [{ path: 'mechanics/conversion.json', id: 'conversion', name: 'Conversion', status: 'proposed' }]);
});

test('a save with the current sha256 replaces the file and keeps a backup', async t => {
  const { content, backups, save } = await startHub(t);
  const document = { ...mechanic, status: 'accepted' };
  const response = await save({ path: 'mechanics/conversion.json', sha256: sha256(original), document });
  assert.equal(response.status, 200);
  const written = await readFile(join(content, 'mechanics', 'conversion.json'), 'utf8');
  assert.equal(written, JSON.stringify(document, null, 2) + '\n');
  assert.deepEqual(await response.json(), { path: 'mechanics/conversion.json', sha256: sha256(written) });
  const saved = await readdir(backups);
  assert.equal(saved.length, 1);
  assert.match(saved[0], /mechanics__conversion\.json$/);
  assert.equal(await readFile(join(backups, saved[0]), 'utf8'), original);
  assert.deepEqual((await readdir(join(content, 'mechanics'))), ['conversion.json']);
});

test('a save against a changed file returns 409 and leaves the file unchanged', async t => {
  const { content, save } = await startHub(t);
  const file = join(content, 'mechanics', 'conversion.json');
  const agentEdit = JSON.stringify({ ...mechanic, name: 'Conversion (agent)' }, null, 2) + '\n';
  await writeFile(file, agentEdit);
  const response = await save({
    path: 'mechanics/conversion.json', sha256: sha256(original), document: { ...mechanic, status: 'verified' },
  });
  assert.equal(response.status, 409);
  assert.match((await response.json()).error, /changed on disk/);
  assert.equal(await readFile(file, 'utf8'), agentEdit);
});

test('concurrent saves from the same version: one wins, the other gets 409', async t => {
  const { content, save } = await startHub(t);
  const responses = await Promise.all(['accepted', 'verified'].map(status => save({
    path: 'mechanics/conversion.json', sha256: sha256(original), document: { ...mechanic, status },
  })));
  assert.deepEqual(responses.map(response => response.status).sort(), [200, 409]);
  const winner = responses.findIndex(response => response.status === 200);
  const written = JSON.parse(await readFile(join(content, 'mechanics', 'conversion.json'), 'utf8'));
  assert.equal(written.status, ['accepted', 'verified'][winner]);
});

test('invalid documents and unknown versions are rejected without writing', async t => {
  const { content, save } = await startHub(t);
  const file = join(content, 'mechanics', 'conversion.json');
  for (const [document, field] of [
    [{ ...mechanic, status: 'done' }, 'status'],
    [{ ...mechanic, version: 2 }, 'version'],
    [{ ...mechanic, hacked: true }, 'hacked'],
  ]) {
    const response = await save({ path: 'mechanics/conversion.json', sha256: sha256(original), document });
    assert.equal(response.status, 400);
    const result = await response.json();
    assert.equal(result.errors[0].field, field);
  }
  assert.equal(await readFile(file, 'utf8'), original);
});

test('writes outside balance, mechanics and attributes are refused', async t => {
  const { root, content, save } = await startHub(t);
  const race = join(content, 'races', 'humans', 'race.json');
  for (const path of ['races/humans/race.json', '../outside/x.json', 'mechanics/../races/humans/race.json',
    'mechanics/sub/x.json', '/etc/x.json', 'feedback/x.json']) {
    const response = await save({ path, sha256: null, document: mechanic });
    assert.equal(response.status, 400, path);
  }
  assert.equal(await readFile(race, 'utf8'), '{"name":"Humans"}');
  assert.deepEqual(await readdir(join(root, 'outside')), []);

  await symlink(join(root, 'outside'), join(content, 'attributes'));
  const linked = await save({ path: 'attributes/command.json', sha256: null, document: {
    format: 'warlords-attribute', version: 1, id: 'command', name: 'Command', kind: 'hero-skill', summary: 'x',
  } });
  assert.equal(linked.status, 400);
  assert.deepEqual(await readdir(join(root, 'outside')), []);
});

test('new files are created only when absent, and requests are capped and host-checked', async t => {
  const { content, save } = await startHub(t);
  const document = { ...mechanic, id: 'morale', name: 'Morale' };
  assert.equal((await save({ path: 'mechanics/morale.json', sha256: null, document })).status, 201);
  assert.equal((await save({ path: 'mechanics/morale.json', sha256: null, document })).status, 409);
  assert.equal((await save({ path: 'mechanics/conversion.json', sha256: 'abc', document: mechanic })).status, 400);
  const huge = await save({ path: 'mechanics/conversion.json', sha256: sha256(original),
    document: { ...mechanic, notes: 'x'.repeat(300_000) } });
  assert.equal(huge.status, 413);
  const textBody = await fetch(new URL('/api/content-file', (await save('{}')).url), {
    method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: '{}',
  });
  assert.equal(textBody.status, 415);
  assert.equal(await readFile(join(content, 'mechanics', 'conversion.json'), 'utf8'), original);
});

test('comments can target editable files and their fields', async t => {
  const { base } = await startHub(t);
  const comment = target => fetch(base + '/api/feedback', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ target, text: 'Accept this mechanic.', suggestion: '' }),
  });
  assert.equal((await comment({ path: 'mechanics/conversion.json', field: 'status' })).status, 201);
  assert.equal((await comment({ path: 'mechanics/conversion.json', field: null })).status, 201);
  assert.equal((await comment({ path: 'mechanics/conversion.json', field: 'missing' })).status, 400);
  assert.equal((await comment({ path: 'mechanics/absent.json', field: null })).status, 400);
});

test('the backup folder keeps only the newest copies', async t => {
  const { backups, save } = await startHub(t, { HUB_BACKUP_LIMIT: '2' });
  let current = original;
  for (const status of ['accepted', 'implemented', 'verified']) {
    const document = { ...mechanic, status };
    const response = await save({ path: 'mechanics/conversion.json', sha256: sha256(current), document });
    assert.equal(response.status, 200);
    current = JSON.stringify(document, null, 2) + '\n';
  }
  const kept = (await readdir(backups)).sort();
  assert.equal(kept.length, 2);
  assert.match(await readFile(join(backups, kept[1]), 'utf8'), /"status": "implemented"/);
});

test('a balance sheet whose rule names an unknown mechanic is rejected', async t => {
  const { content, save } = await startHub(t);
  const sheet = { format: 'warlords-balance-unit', version: 1, id: 'knight', name: 'Knight', race: 'humans',
    stats: { hits: 150, combat: 11, damage: 30, speed: 14 }, damageType: 'slashing',
    rules: [{ mechanic: 'conversion' }] };
  assert.equal((await save({ path: 'balance/units/knight.json', sha256: null, document: sheet })).status, 201);
  const bad = { ...sheet, rules: [{ mechanic: 'teleport' }] };
  const written = await readFile(join(content, 'balance', 'units', 'knight.json'), 'utf8');
  const response = await save({ path: 'balance/units/knight.json', sha256: sha256(written), document: bad });
  assert.equal(response.status, 400);
  assert.deepEqual((await response.json()).errors, [{ field: 'rules.0.mechanic', message: 'Unknown mechanic teleport' }]);
  assert.equal(await readFile(join(content, 'balance', 'units', 'knight.json'), 'utf8'), written);
});

test('the balance route returns every sheet with its sha256 and the mechanic catalog', async t => {
  const { content, base } = await startHub(t);
  const sheet = { format: 'warlords-balance-unit', version: 1, id: 'knight', name: 'Knight', race: 'humans',
    stats: { hits: 150, combat: 11, damage: 30, speed: 14 }, damageType: 'slashing' };
  await mkdir(join(content, 'balance', 'units'), { recursive: true });
  const text = JSON.stringify(sheet, null, 2) + '\n';
  await writeFile(join(content, 'balance', 'units', 'knight.json'), text);
  const response = await fetch(base + '/api/balance');
  assert.equal(response.status, 200);
  const { units, mechanics, attributes } = await response.json();
  assert.deepEqual(units, [{ path: 'balance/units/knight.json', sha256: sha256(text), document: sheet, errors: [] }]);
  assert.deepEqual(mechanics.map(item => item.document.id), ['conversion']);
  assert.deepEqual(attributes, []);
});
