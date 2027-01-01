import { recent, homeBoard } from './home.js';
import { createServer } from 'node:http';
import { open, readdir, readFile, realpath, stat } from 'node:fs/promises';
import { extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { matchRoute, routes } from '../public/routes.js';
import { buildingUrl, referenceUrl } from '../public/urls.js';
import {
  addFeedback, loadContent, loadReference, loadTask, loadTasks,
  loadKnowledgeIndex, loadKnowledgePage, loadManualRows, loadReferenceSounds, readFeedback, referenceFiles, renderMarkdown,
  soundFileName, taskCategories, writeJson,
} from './files.js';
import { onUpdateRequested, selectUpdateBatch } from './update-hook.js';
import { referenceKey } from './reference-keys.js';
import { deriveTier } from './schema/index.js';
import { buildingEvolution } from './building-evolution.js';
import { buildingAsset, techTreeRoute } from './tech-tree.js';
import { validateRoute } from './validate-route.js';
import { heroMagicRoute } from './hero-magic.js';
import { productionRoute } from './update-status.js';
import { campaignPath } from './schema/campaign.js';
import { loadProvinces, worldRoute } from './world-route.js';
import { comparisonsRoute } from './comparisons.js';
import { decisionsRoute } from './decisions.js';
import { historyRoute } from './history.js';
import { loadSearchIndex } from './search-index.js';
import { rejectUnlistedHost } from './host-check.js';
import { contentFilesRoute, readContentFile } from './content-files.js';
import { editablePath } from '../public/editable.js';
import { pendingChangesRoute } from './pending-changes.js';
import { loadUiReference, serveUiAsset } from './wbc2-ui.js';
import { loadLayoutPage } from './ui-layout.js';
import { artRoute } from './art.js';
import { raceReferenceRoute } from './race-reference.js';
import { effectsPath, effectsRoute, loadEffects } from './effects.js';
import { loadMechanicsMap } from './mechanics-map.js';
import { matchesRoute } from './matches.js';
import { modulePreloads } from './module-preloads.js';
import { warmPreviews } from './previews.js';
import { pictures, upgrades } from './picture-setup.js';
import { voices } from './voice-setup.js';
import { createRuns } from './runs.js';
import { oneDay, sendBody, sendFile } from './send.js';
import { loadShared } from './shared-parts.js';
import { loadStandards } from './unit-standard.js';
import { aoe2Sections, loadAoe2, loadAoe2Overview, loadAoe2Ui, serveAoe2Asset } from './aoe2.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const publicRoot = join(hub, 'public');
const shell = join(publicRoot, 'index.html');
const tasks = resolve(process.env.HUB_TASKS_DIR || join(hub, '../tasks'));
const content = resolve(process.env.HUB_CONTENT_DIR || join(hub, '../content'));
const knowledge = join(content, 'knowledge');
const feedback = join(content, 'feedback');
const reference = resolve(process.env.HUB_REFERENCE_DIR || join(hub, '../reverse-engineering/extracted'));
const modelRoot = join(content, 'models');
const uiNotes = join(hub, '../reverse-engineering/notes/wbc2-ui.json');
const aoe2UiNotes = join(hub, '../reverse-engineering/notes/aoe2-ui.json');
const backups = resolve(process.env.HUB_BACKUP_DIR || join(hub, 'backups'));
// Art videos and models stay outside git (owner, 2026-12-22).
const artMedia = resolve(process.env.HUB_ART_MEDIA_DIR || join(content, '../../warlords-media'));
const matches = resolve(process.env.HUB_MATCHES_DIR || join(artMedia, 'matches'));
const artMaxUpload = Number(process.env.HUB_ART_MAX_UPLOAD_MB || 1024) * 1024 * 1024;
const modelTypes = {
  '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream',
  '.png': 'image/png', '.jpeg': 'image/jpeg', '.jpg': 'image/jpeg', '.webp': 'image/webp',
};

const runsRoute = createRuns({ content, voices, pictures, upgrades, project: resolve(hub, '..'), directory: resolve(process.env.HUB_STATE_DIR || join(hub, 'state')) });

function json(response, status, data) {
  sendBody(response, status, 'application/json; charset=utf-8', JSON.stringify(data)).catch(error => {
    console.error(error);
    response.destroy();
  });
}

async function body(request, limit = 32_768, tooLarge = 'Comment is too large') {
  if (request.headers['content-type']?.split(';')[0] !== 'application/json') {
    throw Object.assign(new Error('Expected JSON'), { status: 415 });
  }
  const chunks = [];
  let size = 0;
  for await (const chunk of request) {
    size += chunk.length;
    if (size > limit) {
      // Drain the request without retaining its body.
      chunks.length = 0;
    } else {
      chunks.push(chunk);
    }
  }
  if (size > limit) throw Object.assign(new Error(tooLarge), { status: 413 });
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    throw Object.assign(new Error('Invalid JSON'), { status: 400 });
  }
}

function referenceTarget(path) {
  const match = /^reverse-engineering\/extracted\/([a-z-]+\.json)(?:#([a-z0-9/-]+))?$/i.exec(path);
  if (!match) return null;
  return { dataset: Object.keys(referenceFiles).find(key => referenceFiles[key] === match[1]), key: match[2] };
}

const referenceRows = dataset => loadReference(reference, dataset).then(result => result.rows);
const manualRows = () => loadManualRows(reference);

function memoizeLoad(load) {
  const requests = new Map();
  return key => {
    if (!requests.has(key)) requests.set(key, load(key));
    return requests.get(key);
  };
}

async function validTarget(target, loadedContent, loadRows = referenceRows, loadManual = manualRows) {
  if (!target || typeof target.path !== 'string' ||
      (target.field !== null && (typeof target.field !== 'string' || !target.field || target.field.length > 200))) return false;
  const knowledgeTarget = /^knowledge\/([a-z0-9-]+)\.md$/.exec(target.path);
  if (knowledgeTarget) {
    const page = await loadKnowledgePage(knowledge, knowledgeTarget[1]);
    return !!page && (target.field === null || page.headings.includes(target.field));
  }
  const data = loadedContent ?? await loadContent(content);
  const hero = /^races\/([a-z0-9-]+)\/hero\.json$/.exec(target.path);
  const owner = hero && data.races.find(race => race.id === hero[1]);
  const editable = editablePath(target.path) &&
    await readContentFile(content, target.path).then(file => file.document, () => null);
  const effects = target.path === effectsPath ? await loadEffects(content).catch(() => null) : null;
  const campaign = target.path === campaignPath ? await loadProvinces(content).catch(() => null) : null;
  const record = effects || campaign || (editable !== null && typeof editable === 'object' ? editable : null) ||
    Object.values(data).flat().find(item => item.path === target.path) ||
    (owner ? await raceHero(owner) : null);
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
  const match = referenceTarget(target.path);
  if (match) {
    const { dataset, key } = match;
    if (!dataset) return false;
    if (key === undefined) return target.field === null;
    const index = /^\d+$/.test(key) ? Number(key) : undefined;
    if (dataset === 'manual' && index === undefined) return false;
    let rows;
    try {
      rows = dataset === 'manual' ? await loadManual() : await loadRows(dataset);
    } catch (error) {
      if (error.code === 'ENOENT') return false;
      throw error;
    }
    const matches = index === undefined ? rows.filter(row => referenceKey(dataset, row) === key) : [];
    const row = index !== undefined ? rows[index]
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
        const manualRow = (await loadManual())[manual.manual_index];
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

const brandPaths = new Set(['logo', 'mark', 'favicon', 'variants/banner', 'variants/crown', 'variants/stacked']
  .map(name => '/brand/' + name + '.svg'));

const iconPaths = new Set((await readdir(join(publicRoot, 'icons'), { withFileTypes: true }))
  .filter(entry => entry.isFile() && /^[a-z-]+\.svg$/.test(entry.name))
  .map(entry => '/icons/' + entry.name));

const assets = new Map([
  ['/style.css', 'public/style.css'],
  ...['three.module.js', 'three.core.js'].map(name => ['/vendor/build/' + name, 'node_modules/three/build/' + name]),
  ...['loaders/GLTFLoader.js', 'environments/RoomEnvironment.js', 'controls/OrbitControls.js', 'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js', 'libs/meshopt_decoder.module.js']
    .map(name => ['/vendor/addons/' + name, 'node_modules/three/examples/jsm/' + name]),
]);

async function addClientModules(directory, urlPrefix = '') {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const url = urlPrefix + '/' + entry.name;
    if (entry.isDirectory() && /^[a-z0-9-]+$/.test(entry.name)) {
      await addClientModules(join(directory, entry.name), url);
    } else if (entry.isFile() && /^[a-z0-9-]+\.js$/.test(entry.name)) {
      assets.set(url, 'public' + url);
    }
  }
}

await addClientModules(publicRoot);
const preloadLinks = modulePreloads(publicRoot, assets);

// Extracted game files, icons and the logo rarely change; the rest is checked each time.
const rarelyChanges = /^\/(?:reference-assets|reference-sounds|icons|brand)\//;
const serve = (response, file, type, status = 200) => sendFile(response, file, type,
  { status, cache: rarelyChanges.test(response.req?.url ?? '') ? oneDay : undefined });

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

// Use for HTML text nodes. Link paths use validated filename IDs.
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
      <a href="/production/tasks/${task.id}">${task.id} &middot; ${escapeText(task.title)}</a>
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
  return `<a href="/production/tasks">All tasks</a>
    <h1 class="page-heading">${id}${title ? ' · ' + escapeText(title) : ''}</h1>
    ${taskError(error)}
    ${rows ? '<div class="table-wrap"><table aria-label="Task fields"><tbody>' + rows + '</tbody></table></div>' : ''}
    <article class="markdown panel">${renderMarkdown(body).html}</article>`;
}

async function servePage(response, status, markup, title = 'Tasks') {
  const { id } = matchRoute(new URL(response.req.url, 'http://localhost').pathname);
  let html = (await readFile(shell, 'utf8')).replace('</head>', () => preloadLinks(id) + '</head>').replace('</body>', '<script type="module" src="/components/search.js"></script>\n</body>');
  if (markup !== undefined) {
    html = html
      .replace('<title>Warlords Hub</title>', () => '<title>' + escapeText(title) + ' · Warlords Hub</title>')
      .replace('<main id="main"></main>', () => '<main id="main">' + markup + '</main>');
  }
  await sendBody(response, status, 'text/html; charset=utf-8', html);
}

async function serveTasks(response, id) {
  let task;
  let board;
  try {
    if (!id) board = await loadTasks(tasks);
    else task = await loadTask(tasks, id);
  } catch (error) {
    console.error(error);
    return servePage(response, 500, '<p class="empty">' + hubLoadError + '</p><a href="/production/tasks">All tasks</a>');
  }
  if (board) return servePage(response, 200, taskBoard(board));
  if (!task) return servePage(response, 404,
    '<h1 class="page-heading">Page not found</h1><a href="/production/tasks">All tasks</a>', 'Page not found');
  const title = typeof task.frontMatter.title === 'string' && task.frontMatter.title;
  return servePage(response, 200, taskDetail(id, task), title ? id + ' · ' + title : id);
}

async function contentEntries(relative) {
  const directory = join(content, relative);
  try {
    if (await realpath(directory) !== join(await realpath(content), relative)) return [];
    return await readdir(directory, { withFileTypes: true });
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}

async function raceHero(race) {
  const path = 'races/' + race.id + '/hero.json';
  const file = join(content, path);
  try {
    if (await realpath(file) !== join(await realpath(content), path)) return null;
    return { ...JSON.parse(await readFile(file, 'utf8')), path, race: race.id, id: race.id };
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

import { loadCatalog } from './catalog.js';
import { navigationRaces } from './navigation.js';

async function navigationCounts() {
  const [classes, schools, playtests] = await Promise.all([
    contentEntries('heroes/classes'), contentEntries('magic'), contentEntries('playtests'),
  ]);
  const [{ races, maps, units }, board, guide, comments] = await Promise.all([
    loadContent(content), loadTasks(tasks).catch(() => null), loadKnowledgeIndex(knowledge).catch(() => null), readFeedback(feedback).catch(() => null),
  ]);
  return {
    // The menu shows these; one request instead of the full lists (T174).
    counts: { maps: maps.filter(map => !map.draft).length, models: units.filter(unit => unit.model).length,
      ...(board ? { tasks: board.length } : {}), ...(guide ? { guide: guide.length } : {}), ...(comments ? { feedback: comments.length } : {}) },
    races: await navigationRaces(reference, races),
    heroClasses: classes.filter(entry => entry.isDirectory() && /^[a-z0-9-]+$/.test(entry.name)).length,
    schools: schools.filter(entry => entry.isDirectory() && /^[a-z0-9-]+$/.test(entry.name)).length,
    playtests: playtests.filter(entry => entry.isFile() && /^[a-z0-9-]+\.md$/.test(entry.name)).length,
  };
}

async function decisionIndex() {
  const directory = join(content, 'design', 'decisions');
  const entries = await contentEntries('design/decisions');
  return Promise.all(entries.filter(entry => entry.isFile() && /^[a-z0-9-]+\.md$/.test(entry.name))
    .map(async entry => {
      const source = await readFile(join(directory, entry.name), 'utf8');
      const metadata = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/.exec(source)?.[1] ?? '';
      return {
        id: entry.name.slice(0, -3),
        status: /^status:\s*(open|decided)\s*$/m.exec(metadata)?.[1],
      };
    }));
}

const modelMetadata = new Map();

async function readModelClips(file) {
  const handle = await open(file, 'r');
  try {
    // GLB starts with a 12-byte header and the 8-byte JSON chunk header.
    const header = Buffer.alloc(20);
    const { bytesRead } = await handle.read(header, 0, header.length, 0);
    const length = header.readUInt32LE(12);
    if (bytesRead !== header.length || header.toString('ascii', 0, 4) !== 'glTF' ||
        header.readUInt32LE(4) !== 2 || header.toString('ascii', 16) !== 'JSON' ||
        !length || length > 16 * 1024 * 1024 || length > header.readUInt32LE(8) - header.length) {
      return null;
    }
    const chunk = Buffer.alloc(length);
    if ((await handle.read(chunk, 0, length, header.length)).bytesRead !== length) return null;
    return (JSON.parse(chunk.toString('utf8')).animations ?? []).map(clip => clip.name);
  } finally {
    await handle.close();
  }
}

async function modelGap(unit, root) {
  if (!unit.model) return { name: unit.name, race: unit.race, unit: unit.id, problem: 'No model' };
  const expected = Array.isArray(unit.animations) ? unit.animations
    .map(clip => typeof clip === 'string' ? clip : clip?.name).filter(Boolean) : [];
  const gap = problem => ({ name: unit.name, race: unit.race, unit: unit.id, problem });
  if (unit.model !== 'model.glb' || !/^races\/[a-z0-9-]+\/units\/[a-z0-9-]+\/unit\.json$/.test(unit.path)) {
    return gap('Model metadata unavailable');
  }
  const file = join(root, unit.path.replace(/unit\.json$/, 'model.glb'));
  try {
    if (await realpath(file) !== file) return gap('Model metadata unavailable');
    const { mtimeMs } = await stat(file);
    let entry = modelMetadata.get(file);
    if (entry?.mtimeMs !== mtimeMs) {
      entry = { mtimeMs, clips: readModelClips(file) };
      modelMetadata.set(file, entry);
      entry.clips.catch(() => {
        if (modelMetadata.get(file) === entry) modelMetadata.delete(file);
      });
    }
    const clips = await entry.clips;
    if (!clips) return gap('Model metadata unavailable');
    const missing = expected.filter(name => !clips.includes(name));
    return missing.length ? gap('missing: ' + missing.join(', ')) : null;
  } catch (error) {
    if (error.code === 'ENOENT') return gap('Model file missing');
    return gap('Model metadata unavailable');
  }
}

async function hubContent(dashboard) {
  const data = await loadContent(content);
  const catalogs = new Map(data.races.map(race => [race.id, new Map(data.buildings
    .filter(building => building.race === race.id || (!building.race && race.sharedBuildings?.includes(building.id)))
    .sort((a, b) => Number(Boolean(a.race)) - Number(Boolean(b.race)))
    .map(building => [building.id, building]))]));
  const raceHeroes = (await Promise.all(data.races.map(raceHero))).filter(Boolean);
  const extras = {};
  if (dashboard) {
    const root = await realpath(content);
    const [decisions, gaps] = await Promise.all([
      decisionIndex(), Promise.all(data.units.map(unit => modelGap(unit, root))),
    ]);
    extras.decisions = decisions;
    extras.modelGaps = gaps.filter(Boolean);
  }
  return { ...data, ...extras, raceHeroes, units: data.units.map(unit => ({
    ...unit, derivedTier: deriveTier(unit.requires, unit.producedBy, catalogs.get(unit.race)),
  })) };
}

async function inboxRows(comments) {
  const data = await loadContent(content);
  const { batch } = selectUpdateBatch(comments, data.races.map(race => race.path));
  const batchIds = new Set(batch.map(comment => comment.id));
  const loadRows = memoizeLoad(referenceRows);
  const loadManual = memoizeLoad(manualRows);
  const buildings = new Map(data.buildings.filter(building => building.race)
    .map(building => [building.path, buildingUrl(building)]));
  return Promise.all(comments.map(async comment => {
    const { target } = comment;
    const orphaned = Boolean(target?.unresolved) || !await validTarget(target, data, loadRows, loadManual);
    const editable = editablePath(target?.path);
    let targetUrl = buildings.get(target?.path) ??
      (editable ? '/edit/' + target.path.slice(0, -('/' + editable.id + '.json').length) + '/' + editable.id : target?.path === effectsPath ? '/game/effects' : undefined);
    const record = !orphaned && referenceTarget(target?.path);
    if (record) {
      const { dataset, key } = record;
      const stableKey = dataset !== 'manual' && /^\d+$/.test(key)
        ? uniqueReferenceKey(dataset, await loadRows(dataset), Number(key)) : null;
      targetUrl = referenceUrl(dataset, stableKey ?? key);
    }
    return { ...comment, orphaned, nextUpdate: batchIds.has(comment.id), targetUrl };
  }));
}

function uniqueReferenceKey(dataset, rows, index) {
  const key = referenceKey(dataset, rows[index]);
  return key && rows.filter(row => referenceKey(dataset, row) === key).length === 1 ? key : null;
}

const redirects = new Map(routes.filter(([, , redirect]) => redirect)
  .map(([id, , redirect]) => [id, redirect]));

async function movedPage({ id, params }, search) {
  if (redirects.has(id)) return redirects.get(id)(params, search);
  const { dataset, index } = params;
  if (id === 'reference' && index !== undefined && dataset !== 'manual') {
    const result = await loadReference(reference, dataset);
    const key = result && uniqueReferenceKey(dataset, result.rows, Number(index));
    if (key) return referenceUrl(dataset, key) + search;
  }
  return null;
}

createServer({ requireHostHeader: false }, async (request, response) => {
  try {
    if (rejectUnlistedHost(request, response, json)) return;
    const { pathname, search, searchParams } = new URL(request.url, 'http://localhost');
    if (await runsRoute(request, response, pathname, { body, json })) return;
    if (await artRoute(request, response, pathname, searchParams, { body, json, content, media: artMedia, maxUpload: artMaxUpload })) return;
    if (await raceReferenceRoute(request, response, pathname, searchParams, { body, json, content, media: artMedia, reference })) return;
    if (await effectsRoute(request, response, pathname, searchParams, { json, content, media: artMedia })) return;
    if (await contentFilesRoute(request, response, pathname, searchParams, { body, json, content, backups })) return;
    if (await comparisonsRoute(request, response, pathname, searchParams, { body, json, content, reference, directory: resolve(hub, '../reverse-engineering') })) return;
    if (request.method === 'GET' && await heroMagicRoute(pathname, { content, response, json, serve, modelTypes })) return;
    if (request.method === 'GET') {
      if (await matchesRoute(response, pathname, { folder: matches, json, serve })) return;
      if (await productionRoute(pathname, { content, response, json, searchParams })) return;
      const rawPath = request.url.split('?', 1)[0];
      if (/^\/reference-sounds[/\\]/.test(rawPath) || pathname.startsWith('/reference-sounds/')) {
        return await serveReferenceSound(response, rawPath);
      }
      if (rawPath !== pathname && /^\/(?:api\/)?knowledge(?:[\/\\]|$)/.test(rawPath)) {
        return json(response, 404, { error: 'Knowledge page not found' });
      }
      if (pathname === '/api/knowledge') return json(response, 200, await loadKnowledgeIndex(knowledge));
      if (await decisionsRoute(pathname, { content, knowledge, response, json, escapeText })) return;
      if (pathname === '/api/search-index') {
        return json(response, 200, await loadSearchIndex({ content, knowledge, tasks, reference }));
      }
      const route = matchRoute(pathname);
      const { id, params } = route;
      if (rawPath === pathname) {
        const destination = await movedPage(route, search);
        if (destination) {
          response.writeHead(307, { Location: destination });
          return response.end();
        }
      }
      if (id === 'guide') {
        const found = !params.article || await loadKnowledgePage(knowledge, params.article);
        return await servePage(response, found ? 200 : 404);
      }
      if (pathname === '/api/home') {
        const progress = await readFile(join(hub, '../PROGRESS.md'), 'utf8').catch(error => {
          if (error.code === 'ENOENT') return '';
          throw error;
        });
        const board = await loadTasks(tasks);
        return json(response, 200, {
          recent: recent(progress), ...await homeBoard(board, id => loadTask(tasks, id)),
        });
      }
      if (pathname === '/api/tasks') return json(response, 200, await loadTasks(tasks));
      if (pathname.startsWith('/api/tasks/')) {
        const task = await loadTask(tasks, pathname.slice('/api/tasks/'.length));
        return json(response, task ? 200 : 404, task ?? { error: 'Task not found' });
      }
      if (id === 'tasks') {
        return await serveTasks(response, params.task);
      }
      if (pathname === '/api/validate') {
        try {
          return await validateRoute(response, content);
        } catch (error) {
          console.error(error);
          return json(response, 500, { error: hubLoadError });
        }
      }
      if (pathname === '/api/mechanics-map') return json(response, 200, await loadMechanicsMap(content));
      if (pathname === '/api/catalog') {
        const { races } = await loadCatalog(reference, await loadContent(content));
        return json(response, 200, { races });
      }
      if (pathname === '/api/unit-standard') {
        const { unit: report, building } = await loadStandards(content);
        if (report) delete report.shared; // it has its own page and address
        if (building) delete building.shared;
        return report ? json(response, 200, { ...report, building }) : json(response, 404, { error: 'No unit standard.' });
      }
      if (pathname === '/api/shared-parts') {
        const shared = await loadShared(content);
        return shared ? json(response, 200, shared) : json(response, 404, { error: 'No list of shared parts.' });
      }
      if (pathname === '/api/navigation') return json(response, 200, await navigationCounts());
      if (['/api/world/neutrals', '/api/world/provinces'].includes(pathname) || pathname.startsWith('/world-assets/') || pathname.startsWith('/model-assets/neutral/')) return await worldRoute(response, pathname, content, json);
      if (pathname === '/api/content') return json(response, 200, await hubContent(searchParams.has('dashboard')));
      if (/^\/api\/tech-tree(?:\/reference)?$/.test(pathname) || (pathname.startsWith('/model-assets/') && buildingAsset.test(pathname.slice('/model-assets/'.length)))) return await techTreeRoute(response, pathname, searchParams, { content, reference, serve, json });
      if (pathname === '/api/pending-changes') return await pendingChangesRoute(response, content, json);
      if (pathname === '/api/changes') return await historyRoute(response, searchParams, content, json);
      if (pathname === '/api/feedback') {
        const comments = await readFeedback(feedback);
        return json(response, 200, searchParams.has('inbox') ? await inboxRows(comments) : comments);
      }
      if (pathname === '/api/reference/sounds') {
        const { units, buildings, missing } = await loadReferenceSounds(reference);
        return json(response, 200, {
          unit: units[searchParams.get('unit')] ?? null,
          building: buildings[searchParams.get('building')] ?? null,
          missing,
        });
      }
      if (pathname === '/api/ui/layout') return json(response, 200, await loadLayoutPage(content, uiNotes, aoe2UiNotes));
      if (pathname === '/api/reference/ui') return json(response, 200, await loadUiReference(uiNotes, reference));
      if (pathname.startsWith('/reference-assets/ui/')) return await serveUiAsset(response, pathname, { reference, serve, json });
      if (pathname === '/api/reference/aoe2') return json(response, 200, await loadAoe2Overview(reference));
      if (pathname === '/api/reference/aoe2/ui') return json(response, 200, await loadAoe2Ui(aoe2UiNotes, uiNotes, reference));
      if (pathname.startsWith('/api/reference/aoe2/')) {
        const section = pathname.slice('/api/reference/aoe2/'.length);
        if (!Object.hasOwn(aoe2Sections, section)) return json(response, 404, { error: 'Unknown AoE2 section' });
        return json(response, 200, await loadAoe2(reference, section));
      }
      if (pathname.startsWith('/reference-assets/aoe2/')) return await serveAoe2Asset(response, pathname, { reference, serve, json });
      if (pathname.startsWith('/api/reference/')) {
        const manualDetail = /^\/api\/reference\/manual\/(\d+)$/.exec(pathname);
        const result = manualDetail
          ? await loadReference(reference, 'manual', Number(manualDetail[1]))
          : await loadReference(reference, pathname.split('/').at(-1));
        if (result && pathname !== '/api/reference/manual' && !manualDetail) {
          const dataset = pathname.split('/').at(-1);
          result.keys = result.rows.map(row => referenceKey(dataset, row));
        }
        return json(response, result ? 200 : 404, result ?? { error: 'Unknown reference dataset' });
      }
      const campaignAsset = /^\/reference-assets\/campaign\/(map|regions)\.png$/.exec(pathname);
      if (campaignAsset) {
        const file = join(reference, 'campaign', campaignAsset[1] + '.png');
        try {
          await stat(file);
        } catch {
          return json(response, 404, { error: 'Campaign map not found' });
        }
        return await serve(response, file, 'image/png');
      }
      const sheet = /^\/reference-assets\/sheets\/([a-z0-9-]+\/[a-z0-9-]+\.png)$/.exec(pathname);
      if (sheet) {
        const sheetRoot = await realpath(join(reference, 'reference-sheets'));
        const file = await realpath(join(sheetRoot, sheet[1]));
        if (!file.startsWith(sheetRoot + sep)) return json(response, 404, { error: 'Reference sheet not found' });
        return await serve(response, file, 'image/png');
      }
      const evolution = /^\/api\/building-evolution\/([a-z0-9-]+)$/.exec(pathname);
      if (evolution) return json(response, 200, await buildingEvolution({ content, upgrades }, evolution[1]));
      if (pathname === '/api/upgrades') return json(response, 200, await upgrades.overview());
      const card = /^\/ui-pictures\/((?:[a-z0-9-]+\/)?[a-z0-9-]+\.png)$/.exec(pathname);
      if (card) return await serve(response, join(content, 'ui/pictures', card[1]), 'image/png');
      if (pathname.startsWith('/reference-assets/icons/')) {
        const relative = decodeURIComponent(pathname.slice('/reference-assets/'.length));
        if (!/^icons\/(?:upgrades\/[a-z-]+|[a-z]+)\/[A-Za-z0-9_-]+\.png$/.test(relative)) return json(response, 404, { error: 'Icon not found' });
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
      if (pathname === '/manifest.webmanifest') return await serve(response, join(publicRoot, 'manifest.webmanifest'), 'application/manifest+json');
      if (/^\/brand\/icon-(?:180|512)\.png$/.test(rawPath)) return await serve(response, join(publicRoot, rawPath), 'image/png');
      if (rawPath === pathname && (brandPaths.has(pathname) || iconPaths.has(pathname))) {
        return await serve(response, join(publicRoot, pathname), 'image/svg+xml; charset=utf-8');
      }
      if (rawPath === pathname && assets.has(pathname)) {
        return await serve(response, join(hub, assets.get(pathname)),
          pathname.endsWith('.css') ? 'text/css; charset=utf-8' : 'text/javascript; charset=utf-8');
      }
      const acceptsPage = request.headers.accept?.includes('text/html') &&
        !/^\/(?:api|vendor|pages|components|model-assets|reference-assets|icons)(?:\/|$)/.test(pathname);
      if (rawPath === pathname && (id !== 'missing' || acceptsPage)) {
        return await servePage(response, id === 'missing' ? 404 : 200);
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
  // Light copies of new art are made ahead, one at a time (T174).
  if (process.env.HUB_PREVIEW_WARM !== '0') {
    const warm = async () => {
      await warmPreviews([content, artMedia]).catch(console.error);
      setTimeout(warm, 5 * 60_000).unref();
    };
    setTimeout(warm, 15_000).unref();
  }
});
