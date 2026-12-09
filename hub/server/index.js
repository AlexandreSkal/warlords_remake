import { createServer } from 'node:http';
import { readdir, readFile, realpath } from 'node:fs/promises';
import { extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { matchRoute } from '../public/router.js';
import {
  addFeedback, loadContent, loadReference, loadTask, loadTasks,
  loadKnowledgeIndex, loadKnowledgePage, loadManualRows, loadReferenceSounds, readFeedback, referenceFiles, renderMarkdown,
  soundFileName, taskCategories, writeJson,
} from './files.js';
import { onUpdateRequested } from './update-hook.js';
import { referenceKey } from './reference-keys.js';
import { validateRoute } from './validate-route.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const publicRoot = join(hub, 'public');
const shell = join(publicRoot, 'index.html');
const tasks = resolve(process.env.HUB_TASKS_DIR || join(hub, '../tasks'));
const content = resolve(process.env.HUB_CONTENT_DIR || join(hub, '../content'));
const knowledge = join(content, 'knowledge');
const feedback = join(content, 'feedback');
const reference = resolve(process.env.HUB_REFERENCE_DIR || join(hub, '../reverse-engineering/extracted'));
const modelRoot = join(content, 'models');
const modelTypes = {
  '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream',
  '.png': 'image/png', '.jpeg': 'image/jpeg', '.jpg': 'image/jpeg', '.webp': 'image/webp',
};

function json(response, status, data) {
  response.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  });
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
  const knowledgeTarget = /^knowledge\/([a-z0-9-]+)\.md$/.exec(target.path);
  if (knowledgeTarget) {
    const page = await loadKnowledgePage(knowledge, knowledgeTarget[1]);
    return !!page && (target.field === null || page.headings.includes(target.field));
  }
  const data = await loadContent(content);
  const record = Object.values(data).flat().find(item => item.path === target.path);
  if (record) {
    if (target.field === null) return true;
    if (data.races.includes(record) && target.field === 'units') return true;
    let value = record;
    for (const part of target.field.split('.')) {
      if (value === null || typeof value !== 'object' || !part ||
          (Array.isArray(value) && !/^(?:0|[1-9][0-9]*)$/.test(part)) ||
          !Object.hasOwn(value, part)) return false;
      value = value[part];
    }
    return true;
  }
  const match = /^reverse-engineering\/extracted\/([a-z-]+\.json)(?:#([a-z0-9/-]+))?$/i.exec(target.path);
  if (match) {
    const dataset = Object.keys(referenceFiles).find(key => referenceFiles[key] === match[1]);
    if (!dataset) return false;
    const key = match[2];
    if (key === undefined) return target.field === null;
    const index = /^\d+$/.test(key) ? Number(key) : undefined;
    if (dataset === 'manual' && index === undefined) return false;
    const { rows } = await loadReference(reference, dataset, index);
    const matches = index === undefined ? rows.filter(row => referenceKey(dataset, row) === key) : [];
    const row = index !== undefined ? rows[dataset === 'manual' ? 0 : index]
      : matches.length === 1 ? matches[0] : undefined;
    if (!row) return false;
    const manualPrefix = 'manual_by_race.';
    if (dataset === 'units' && target.field?.startsWith(manualPrefix)) {
      const entry = row.manual_by_race;
      const group = target.field.slice(manualPrefix.length);
      if (!entry || !Object.hasOwn(entry, group)) return false;
      const manual = entry[group];
      if (!Number.isInteger(manual?.manual_index) || manual.manual_index < 0) return false;
      try {
        const manualRow = (await loadManualRows(reference))[manual.manual_index];
        return !!manualRow && typeof manualRow.name === 'string' &&
          manualRow.name === manual.name && manualRow.race === group;
      } catch (error) {
        if (error.code === 'ENOENT' || error instanceof SyntaxError) return false;
        throw error;
      }
    }
    if (target.field === 'sounds' && ['units', 'buildings', 'manual'].includes(dataset)) return true;
    return target.field === null || Object.hasOwn(row, target.field);
  }
  return target.field === null && ['content/', 'content/races/', 'content/world/', 'content/buildings/shared/', 'reverse-engineering/extracted/'].includes(target.path);
}

const assets = new Map([
  ['/style.css', 'public/style.css'],
  ...['three.module.js', 'three.core.js'].map(name => ['/vendor/build/' + name, 'node_modules/three/build/' + name]),
  ...['loaders/GLTFLoader.js', 'controls/OrbitControls.js', 'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js']
    .map(name => ['/vendor/addons/' + name, 'node_modules/three/examples/jsm/' + name]),
]);

async function addClientModules(directory, urlPrefix = '') {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const url = urlPrefix + '/' + entry.name;
    if (entry.isDirectory()) {
      await addClientModules(join(directory, entry.name), url);
    } else if (entry.isFile() && /^[a-z0-9-]+\.js$/.test(entry.name)) {
      assets.set(url, 'public' + url);
    }
  }
}

await addClientModules(publicRoot);

async function serve(response, file, type, status = 200) {
  const data = await readFile(file);
  response.writeHead(status, { 'Content-Type': type, 'X-Content-Type-Options': 'nosniff' });
  response.end(data);
}

async function serveReferenceSound(response, rawPath) {
  const match = /^\/reference-sounds\/(speech|sfx)\/([^/]+)$/.exec(rawPath);
  const notFound = () => json(response, 404, { error: 'Sound not found' });
  if (!match || !soundFileName.test(match[2])) return notFound();
  const [, category, name] = match;
  const { listed } = await loadReferenceSounds(reference);
  if (!listed?.[category].has(name)) return notFound();
  const root = await realpath(reference);
  const directory = join(root, 'sounds', category);
  try {
    const file = await realpath(join(directory, name));
    if (!file.startsWith(directory + sep)) return notFound();
    return await serve(response, file, 'audio/wav');
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return notFound();
    throw error;
  }
}

// Task file values go only into HTML text nodes. Link paths use validated filename IDs.
function escapeText(value) {
  return String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
}

function taskError(error) {
  return error ? '<span class="task-error">Task file error: ' + escapeText(error) + '</span>' : '';
}

const hubLoadError = 'Unable to load Hub data. Check the server log.';

function taskBoard(records) {
  const groups = taskCategories.map(category => {
    const group = records.filter(task => task.category === category);
    const label = category + ' (' + group.length + ')';
    const cards = group.map(task => `<li class="panel">
      <a href="/tasks/${task.id}">${task.id} &middot; ${escapeText(task.title)}</a>
      ${task.status ? '<small>' + escapeText(task.status) + '</small>' : ''} ${taskError(task.error)}
      ${category === 'Todo by user' && task.owner_action
        ? '<p class="task-action">Your action: ' + escapeText(task.owner_action) + '</p>' : ''}
    </li>`).join('');
    const items = cards ? '<ul class="task-list">' + cards + '</ul>' : '<p class="empty">No tasks.</p>';
    return category === 'Closed'
      ? `<details id="closed-tasks"><summary>${label}</summary>${items}</details>`
      : `<section class="task-group"><h2>${label}</h2>${items}</section>`;
  });
  return '<h1 class="page-heading">Tasks</h1>' + groups.join('');
}

function taskDetail(id, { frontMatter, body, error }) {
  const rows = Object.entries(frontMatter).map(([field, value]) =>
    `<tr><th scope="row">${escapeText(field)}</th><td>${escapeText(Array.isArray(value) ? value.join(', ') : value)}</td></tr>`).join('');
  const title = typeof frontMatter.title === 'string' ? frontMatter.title : '';
  return `<a href="/tasks">All tasks</a>
    <h1 class="page-heading">${id}${title ? ' · ' + escapeText(title) : ''}</h1>
    ${taskError(error)}
    ${rows ? '<div class="table-wrap"><table aria-label="Task fields"><tbody>' + rows + '</tbody></table></div>' : ''}
    <article class="markdown panel">${renderMarkdown(body).html}</article>`;
}

async function serveTaskPage(response, status, markup, title = 'Tasks') {
  const html = await readFile(shell, 'utf8');
  response.writeHead(status, {
    'Content-Type': 'text/html; charset=utf-8',
    'X-Content-Type-Options': 'nosniff',
    'Cache-Control': 'no-store',
  });
  response.end(html
    .replace('<title>Warlords Hub</title>', () => '<title>' + escapeText(title) + ' · Warlords Hub</title>')
    .replace('<main id="main"></main>', () => '<main id="main">' + markup + '</main>'));
}

async function serveTasks(response, pathname) {
  const isBoard = pathname === '/tasks' || pathname === '/tasks/';
  const id = pathname.slice('/tasks/'.length).replace(/\/$/, '');
  let task;
  let board;
  try {
    if (isBoard) board = await loadTasks(tasks);
    else task = await loadTask(tasks, id);
  } catch (error) {
    console.error(error);
    return serveTaskPage(response, 500, '<p class="empty">' + hubLoadError + '</p><a href="/tasks">All tasks</a>');
  }
  if (board) return serveTaskPage(response, 200, taskBoard(board));
  if (!task) return serveTaskPage(response, 404,
    '<h1 class="page-heading">Page not found</h1><a href="/tasks">All tasks</a>', 'Page not found');
  const title = typeof task.frontMatter.title === 'string' && task.frontMatter.title;
  return serveTaskPage(response, 200, taskDetail(id, task), title ? id + ' · ' + title : id);
}

createServer(async (request, response) => {
  try {
    const { pathname, searchParams } = new URL(request.url, 'http://localhost');
    if (request.method === 'GET') {
      const rawPath = request.url.split('?', 1)[0];
      if (/^\/reference-sounds[/\\]/.test(rawPath) || pathname.startsWith('/reference-sounds/')) {
        return await serveReferenceSound(response, rawPath);
      }
      if (rawPath !== pathname && /^\/(?:api\/)?knowledge(?:[\/\\]|$)/.test(rawPath)) {
        return json(response, 404, { error: 'Knowledge page not found' });
      }
      if (pathname === '/api/knowledge') return json(response, 200, await loadKnowledgeIndex(knowledge));
      if (pathname.startsWith('/api/knowledge/')) {
        const page = await loadKnowledgePage(knowledge, pathname.slice('/api/knowledge/'.length));
        return json(response, page ? 200 : 404, page ?? { error: 'Knowledge page not found' });
      }
      if (pathname === '/knowledge' || pathname.startsWith('/knowledge/')) {
        const id = pathname.slice('/knowledge/'.length).replace(/\/$/, '');
        const found = pathname === '/knowledge' || pathname === '/knowledge/' ||
          await loadKnowledgePage(knowledge, id);
        return await serve(response, shell, 'text/html; charset=utf-8', found ? 200 : 404);
      }
      if (pathname === '/api/tasks') return json(response, 200, await loadTasks(tasks));
      if (pathname.startsWith('/api/tasks/')) {
        const task = await loadTask(tasks, pathname.slice('/api/tasks/'.length));
        return json(response, task ? 200 : 404, task ?? { error: 'Task not found' });
      }
      if (pathname === '/tasks' || pathname.startsWith('/tasks/')) {
        return await serveTasks(response, pathname);
      }
      if (pathname === '/api/validate') {
        try {
          return await validateRoute(response, content);
        } catch (error) {
          console.error(error);
          return json(response, 500, { error: hubLoadError });
        }
      }
      if (pathname === '/api/content') return json(response, 200, await loadContent(content));
      if (pathname === '/api/feedback') return json(response, 200, await readFeedback(feedback));
      if (pathname === '/api/reference/sounds') {
        const { units, buildings, missing } = await loadReferenceSounds(reference);
        return json(response, 200, {
          unit: units[searchParams.get('unit')] ?? null,
          building: buildings[searchParams.get('building')] ?? null,
          missing,
        });
      }
      if (pathname.startsWith('/api/reference/')) {
        const manualDetail = /^\/api\/reference\/manual\/(\d+)$/.exec(pathname);
        const result = manualDetail
          ? await loadReference(reference, 'manual', Number(manualDetail[1]))
          : await loadReference(reference, pathname.split('/').at(-1));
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
        const entity = /^(races\/[a-z0-9-]+\/units\/[a-z0-9-]+)\//.exec(relative)?.[1];
        const directory = entity ? join(content, entity) : modelRoot;
        const file = await realpath(join(entity ? content : modelRoot, relative));
        const expected = join(await realpath(content), entity ?? 'models');
        if (await realpath(directory) !== expected || !file.startsWith(expected + sep)) {
          return json(response, 404, { error: 'Model asset not found' });
        }
        return await serve(response, file, type);
      }
      if (rawPath === pathname && assets.has(pathname)) {
        return await serve(response, join(hub, assets.get(pathname)),
          pathname.endsWith('.css') ? 'text/css; charset=utf-8' : 'text/javascript; charset=utf-8');
      }
      if (rawPath === pathname && matchRoute(pathname).id !== 'missing') {
        return await serve(response, shell, 'text/html; charset=utf-8');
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
        feedbackDirectory: feedback,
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
    const message = status === 500 ? hubLoadError
      : error.code ? (status === 404 ? 'Not found' : 'Unable to complete request')
        : error.message;
    json(response, status, { error: message });
  }
}).listen(Number(process.env.HUB_PORT ?? 5173), process.env.HUB_HOST ?? '0.0.0.0', function () {
  const { address, port } = this.address();
  console.log('Warlords Hub listening on ' + address + ':' + port);
});
