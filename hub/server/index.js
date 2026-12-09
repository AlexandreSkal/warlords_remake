import { createServer } from 'node:http';
import { readFile, realpath } from 'node:fs/promises';
import { extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { addFeedback, loadContent, loadReference, readFeedback, referenceFiles, writeJson } from './files.js';
import { onUpdateRequested } from './update-hook.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const content = resolve(hub, '../content');
const feedback = join(content, 'feedback');
const reference = resolve(process.env.HUB_REFERENCE_DIR || join(hub, '../reverse-engineering/extracted'));
const modelRoot = join(content, 'models');
const modelTypes = {
  '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream',
  '.png': 'image/png', '.jpeg': 'image/jpeg', '.jpg': 'image/jpeg', '.webp': 'image/webp',
};

function json(response, status, data) {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(data));
}

async function body(request) {
  if (request.headers['content-type']?.split(';')[0] !== 'application/json') {
    throw Object.assign(new Error('Expected JSON'), { status: 415 });
  }
  const chunks = [];
  let size = 0;
  for await (const chunk of request) {
    size += chunk.length;
    if (size > 32_768) {
      // Drain the request without retaining its body.
      chunks.length = 0;
    } else {
      chunks.push(chunk);
    }
  }
  if (size > 32_768) throw Object.assign(new Error('Comment is too large'), { status: 413 });
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    throw Object.assign(new Error('Invalid JSON'), { status: 400 });
  }
}

async function validTarget(target) {
  if (!target || typeof target.path !== 'string' ||
      (target.field !== null && (typeof target.field !== 'string' || !target.field || target.field.length > 200))) return false;
  const data = await loadContent(content);
  const record = Object.values(data).flat().find(item => item.path === target.path);
  if (record) {
    if (target.field === null) return true;
    if (record.path.startsWith('races/') && target.field === 'units') return true;
    const [section, ...nested] = target.field.split('.');
    if (!Object.hasOwn(record, section)) return false;
    return !nested.length || (section === 'stats' && record.stats && Object.hasOwn(record.stats, nested.join('.')));
  }
  const match = /^reverse-engineering\/extracted\/([a-z-]+\.json)(?:#(\d+))?$/.exec(target.path);
  if (match) {
    const dataset = Object.keys(referenceFiles).find(key => referenceFiles[key] === match[1]);
    if (!dataset) return false;
    if (match[2] === undefined) return target.field === null;
    const { rows } = await loadReference(reference, dataset);
    const index = Number(match[2]);
    const row = dataset === 'manual' ? rows.find(item => item.manual_index === index) : rows[index];
    return !!row && (target.field === null || Object.hasOwn(row, target.field));
  }
  return target.field === null && ['content/', 'content/races/', 'content/worlds/', 'content/models/', 'reverse-engineering/extracted/'].includes(target.path);
}

const assets = new Map([
  ['/app.js', 'public/app.js'], ['/viewer.js', 'public/viewer.js'], ['/style.css', 'public/style.css'],
  ...['three.module.js', 'three.core.js'].map(name => ['/vendor/build/' + name, 'node_modules/three/build/' + name]),
  ...['loaders/GLTFLoader.js', 'controls/OrbitControls.js', 'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js']
    .map(name => ['/vendor/addons/' + name, 'node_modules/three/examples/jsm/' + name]),
]);
async function serve(response, file, type) {
  const data = await readFile(file);
  response.writeHead(200, { 'Content-Type': type, 'X-Content-Type-Options': 'nosniff' });
  response.end(data);
}

createServer(async (request, response) => {
  try {
    const { pathname } = new URL(request.url, 'http://localhost');
    if (request.method === 'GET') {
      if (pathname === '/api/content') return json(response, 200, await loadContent(content));
      if (pathname === '/api/feedback') return json(response, 200, await readFeedback(feedback));
      if (pathname.startsWith('/api/reference/')) {
        const result = await loadReference(reference, pathname.split('/').at(-1));
        return json(response, result ? 200 : 404, result ?? { error: 'Unknown reference dataset' });
      }
      if (pathname.startsWith('/reference-assets/icons/')) {
        const relative = decodeURIComponent(pathname.slice('/reference-assets/'.length));
        if (!/^icons\/[a-z]+\/[A-Za-z0-9_-]+\.png$/.test(relative)) return json(response, 404, { error: 'Icon not found' });
        const iconRoot = await realpath(join(reference, 'icons'));
        const file = await realpath(join(reference, relative));
        if (!file.startsWith(iconRoot + sep)) return json(response, 404, { error: 'Icon not found' });
        return await serve(response, file, 'image/png');
      }
      if (pathname.startsWith('/model-assets/')) {
        const relative = decodeURIComponent(pathname.slice('/model-assets/'.length));
        const type = modelTypes[extname(relative).toLowerCase()];
        if (!type || !relative.split('/').every(segment => /^[a-z0-9_-][a-z0-9_. -]*$/i.test(segment))) {
          return json(response, 404, { error: 'Model asset not found' });
        }
        const file = await realpath(join(modelRoot, relative));
        if (!file.startsWith(await realpath(modelRoot) + sep)) return json(response, 404, { error: 'Model asset not found' });
        return await serve(response, file, type);
      }
      if (assets.has(pathname)) {
        return await serve(response, join(hub, assets.get(pathname)),
          pathname.endsWith('.css') ? 'text/css; charset=utf-8' : 'text/javascript; charset=utf-8');
      }
      if (/^\/(?:$|(?:design|levels|models|reference)\/?$|(?:design|levels|models|reference)\/[a-z0-9/-]+$)/.test(pathname)) {
        return await serve(response, join(hub, 'public/index.html'), 'text/html; charset=utf-8');
      }
    }
    if (request.method === 'POST' && pathname === '/api/feedback') {
      const input = await body(request);
      const text = typeof input?.text === 'string' ? input.text.trim() : '';
      const suggestion = typeof input?.suggestion === 'string' ? input.suggestion.trim() : '';
      if (!text || text.length > 4000 || suggestion.length > 4000 || !await validTarget(input.target)) {
        return json(response, 400, { error: 'Provide a valid target and up to 4,000 characters per field.' });
      }
      const { path, field } = input.target;
      return json(response, 201, await addFeedback(feedback, { target: { path, field }, text, suggestion }));
    }
    if (request.method === 'POST' && pathname === '/api/update') {
      await body(request);
      const update = await onUpdateRequested({ timestamp: new Date().toISOString() }, {
        saveSnapshot: snapshot => writeJson(feedback, 'update-request.json', snapshot),
      }).catch(error => {
        if (error.status === 429) response.setHeader('Retry-After', error.retryAfter);
        throw error;
      });
      return json(response, 200, update);
    }
    json(response, 404, { error: 'Not found' });
  } catch (error) {
    const status = error.status ?? (error.code === 'ENOENT' ? 404 : error instanceof URIError ? 400 : 500);
    if (status === 500) console.error(error);
    json(response, status, status === 500 ? { error: 'Unable to load Hub data. Check the server log.' } : { error: error.message });
  }
}).listen(Number(process.env.HUB_PORT ?? 5173), process.env.HUB_HOST ?? '0.0.0.0', function () {
  const { address, port } = this.address();
  console.log('Warlords Hub listening on ' + address + ':' + port);
});
