import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadContent, loadTasks, writeJson } from '../server/files.js';
import { worldRoute } from '../server/world-route.js';

const content = fileURLToPath(new URL('../../content/', import.meta.url));

test('every map of the start menu has a page with its pictures', async () => {
  const { maps } = JSON.parse(await readFile(join(content, 'test-layouts.json'), 'utf8'));
  const pages = (await loadContent(content)).maps;
  for (const { id, name } of maps) {
    const page = pages.find(item => item.level === id);
    assert.ok(page, id + ' has no content/world/maps/<id>/map.json with this level');
    assert.equal(page.name, name);
    assert.ok(page.pictures.length, id + ' has no picture');
    for (const { file } of page.pictures) await stat(join(content, 'world/maps', page.id, file));
  }
});

test('a picture of a map is served by its own type, and nothing else of its folder', async t => {
  const root = await mkdtemp(join(tmpdir(), 'hub-maps-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeJson(join(root, 'world/maps/vale'), 'map.json', { name: 'Vale' });
  await writeFile(join(root, 'world/maps/vale/whole.jpg'), 'picture');
  const get = path => new Promise((resolve, reject) => {
    const response = { req: { method: 'GET', headers: {} }, writeHead(status, headers) { this.status = status; this.headers = headers; },
      end() { resolve({ status: this.status, type: this.headers['Content-Type'] }); } };
    worldRoute(response, path, root, (_, status) => resolve({ status })).catch(reject);
  });
  assert.deepEqual(await get('/world-assets/world/maps/vale/whole.jpg'), { status: 200, type: 'image/jpeg' });
  assert.equal((await get('/world-assets/world/maps/vale/map.json')).status, 404);
  assert.equal((await get('/world-assets/world/maps/vale/other.jpg')).status, 404);
});

test('the provinces come with the battlefield of the campaign', async t => {
  const root = await mkdtemp(join(tmpdir(), 'hub-maps-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeJson(join(root, 'world'), 'etheria.json', { provinces: [] });
  const get = () => worldRoute(null, '/api/world/provinces', root, (_, status, body) => body);
  assert.deepEqual(await get(), { provinces: [] });
  await writeJson(join(root, 'world/etheria'), 'campaign.json', { battlefield: 'L_Match', chances: {} });
  assert.deepEqual(await get(), { provinces: [], battlefield: 'L_Match' });
});

test('a task says its areas', async t => {
  const root = await mkdtemp(join(tmpdir(), 'hub-maps-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(join(root, 'T001-a.md'), '---\nid: T001\ntitle: A\nstatus: todo\narea: [hub, map]\n---\n');
  assert.deepEqual((await loadTasks(root))[0].area, ['hub', 'map']);
});
