import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { get as httpGet } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { after, before, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { brotliDecompressSync } from 'node:zlib';
import sharp from 'sharp';
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { addFile, createArt } from '../server/art.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
let root;
let server;
let origin;
let art;

const get = (path, headers = {}) => new Promise((resolve, reject) => {
  httpGet(origin + path, { headers }, response => {
    const chunks = [];
    response.on('data', chunk => chunks.push(chunk));
    response.on('end', () => resolve({ status: response.statusCode, headers: response.headers, body: Buffer.concat(chunks) }));
  }).on('error', reject);
});
const base = '/art-media/elves/scout/';

async function glb() {
  const document = new Document();
  const buffer = document.createBuffer();
  const accessor = (type, array) => document.createAccessor().setType(type).setArray(array).setBuffer(buffer);
  const image = await sharp({ create: { width: 2048, height: 2048, channels: 3, noise: { type: 'gaussian', mean: 120, sigma: 30 }, background: '#888' } }).png().toBuffer();
  const texture = document.createTexture('skin').setImage(image).setMimeType('image/png');
  const primitive = document.createPrimitive().setMaterial(document.createMaterial().setBaseColorTexture(texture))
    .setAttribute('POSITION', accessor('VEC3', new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0])))
    .setAttribute('TEXCOORD_0', accessor('VEC2', new Float32Array([0, 0, 1, 0, 0, 1])))
    .setIndices(accessor('SCALAR', new Uint16Array([0, 1, 2])));
  document.createScene().addChild(document.createNode('body').setMesh(document.createMesh().addPrimitive(primitive)));
  return Buffer.from(await new NodeIO().writeBinary(document));
}

before(async () => {
  root = await mkdtemp(join(tmpdir(), 'hub-send-'));
  const content = join(root, 'content');
  const media = join(root, 'media');
  await mkdir(content);
  await createArt(content, { race: 'elves', unit: 'scout', name: 'Scout' });
  const slot = { race: 'elves', unit: 'scout', stage: 'concept', slot: 'character' };
  const picture = await sharp({ create: { width: 2048, height: 2048, channels: 3, background: '#345' } }).png().toBuffer();
  await addFile({ content, media }, { ...slot, name: 'a.png', data: picture });
  await addFile({ content, media }, { ...slot, slot: 'broken', name: 'a.png', data: Buffer.from('not a picture') });
  art = await addFile({ content, media }, { ...slot, stage: 'model', slot: 'body', name: 'body.glb', data: await glb() });
  await writeFile(join(root, 'notes.json'), '{}');
  server = spawn(process.execPath, ['server/index.js'], { cwd: hub, stdio: ['ignore', 'pipe', 'inherit'],
    env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0', HUB_CONTENT_DIR: content, HUB_TASKS_DIR: join(root, 'tasks'),
      HUB_ART_MEDIA_DIR: media, HUB_CACHE_DIR: join(root, 'cache'), HUB_REFERENCE_DIR: join(root, 'reference'), HUB_PREVIEW_WARM: '0' } });
  for await (const line of createInterface({ input: server.stdout })) {
    const port = /:(\d+)$/.exec(line)?.[1];
    if (port) { origin = 'http://127.0.0.1:' + port; break; }
  }
});
after(async () => {
  server.kill();
  await rm(root, { recursive: true, force: true });
});

test('text is compressed and an unchanged file is not sent again', async () => {
  const plain = await get('/style.css');
  const small = await get('/style.css', { 'accept-encoding': 'gzip, br' });
  assert.equal(small.headers['content-encoding'], 'br');
  assert.ok(small.body.length < plain.body.length / 3);
  assert.deepEqual(brotliDecompressSync(small.body), plain.body);
  const again = await get('/style.css', { 'if-none-match': small.headers.etag });
  assert.equal(again.status, 304);
  assert.equal(again.body.length, 0);
});

test('data and pages answer 304 until they change', async () => {
  for (const path of ['/api/art/elves/scout', '/production/art']) {
    const first = await get(path, { accept: 'text/html' });
    assert.equal(first.status, 200);
    assert.equal((await get(path, { accept: 'text/html', 'if-none-match': first.headers.etag })).status, 304);
  }
});

test('a page names its scripts up front', async () => {
  const html = (await get('/production/art/elves/scout')).body.toString();
  for (const script of ['/bootstrap.js', '/pages/art-unit.js', '/art-data.js', '/dom.js']) {
    assert.ok(html.includes('<link rel="modulepreload" href="' + script + '">'), script);
  }
  assert.ok(!html.includes('/viewer.js'), 'the 3D code loads only when a model opens');
});

test('a picture has small copies the browser may keep for good', async () => {
  const hash = art.slots['concept/character'].versions[0].files[0].sha256.slice(0, 8);
  const small = await get(base + 'concept/character/v001/a.png?w=480&v=' + hash);
  assert.equal(small.headers['content-type'], 'image/webp');
  assert.equal((await sharp(small.body).metadata()).width, 480);
  assert.match(small.headers['cache-control'], /immutable/);
  const original = await get(base + 'concept/character/v001/a.png');
  assert.equal(original.headers['content-type'], 'image/png');
  assert.equal(original.headers['cache-control'], 'no-cache');
  assert.equal((await get(base + 'concept/character/v001/a.png', { 'if-none-match': original.headers.etag })).status, 304);
});

test('the original goes out when there is no light copy, and is not kept as one', async () => {
  for (const variant of ['480', '481', 'light']) {
    const answer = await get(base + 'concept/broken/v001/a.png?v=01234567&w=' + variant);
    assert.equal(answer.status, 200);
    assert.equal(answer.body.toString(), 'not a picture');
    assert.equal(answer.headers['cache-control'], 'no-cache');
  }
});

test('a model has a light copy with the same parts', async () => {
  const original = await get(base + 'model/body/v001/body.glb');
  const light = await get(base + 'model/body/v001/body.glb?w=light');
  assert.equal(light.headers['content-type'], 'model/gltf-binary');
  assert.ok(light.body.length < original.body.length / 3, light.body.length + ' of ' + original.body.length);
  await MeshoptDecoder.ready;
  const document = await new NodeIO().registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder }).readBinary(new Uint8Array(light.body));
  assert.equal(document.getRoot().listNodes()[0].getName(), 'body');
  assert.deepEqual(document.getRoot().listTextures()[0].getSize(), [1024, 1024]);
});

test('the menu gets its counts in one request', async () => {
  const { counts } = JSON.parse((await get('/api/navigation')).body);
  assert.deepEqual(counts, { worlds: 0, models: 0, tasks: 0, guide: 0, feedback: 0 });
});
