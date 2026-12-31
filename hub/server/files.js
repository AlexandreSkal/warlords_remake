import { randomUUID } from 'node:crypto';
import { constants } from 'node:fs';
import { lstat, mkdir, open, readdir, readFile, rename, stat, unlink, writeFile } from 'node:fs/promises';
import { join } from 'node:path';

const soundKinds = ['select', 'order', 'ready', 'deathblow', 'other'];
export const soundFileName = /^[a-z0-9_-]+\.wav$/i;
const soundCatalogs = new Map();

export async function loadReferenceSounds(root) {
  const units = Object.create(null);
  const buildings = Object.create(null);
  let catalog;
  let mtimeMs, size;
  const path = join(root, 'sounds.json');
  try {
    ({ mtimeMs, size } = await stat(path));
    const cached = soundCatalogs.get(path);
    if (cached?.mtimeMs === mtimeMs && cached.size === size) return cached.catalog;
    catalog = await readJson(path);
  } catch (error) {
    soundCatalogs.delete(path);
    if (error.code === 'ENOENT') return { units, buildings, missing: true };
    if (error instanceof SyntaxError) throw Object.assign(new Error('Could not read sound catalog.'), { status: 404 });
    throw error;
  }
  const isWav = file => typeof file === 'string' && soundFileName.test(file);
  for (const [code, groups] of Object.entries(catalog?.units ?? {})) {
    units[code] = Object.fromEntries(soundKinds.map(kind => [
      kind, Array.isArray(groups?.[kind]) ? groups[kind].filter(isWav) : [],
    ]));
  }
  for (const [code, file] of Object.entries(catalog?.buildings ?? {})) {
    if (isWav(file)) buildings[code] = file;
  }
  const listed = {
    speech: new Set(Object.values(units).flatMap(groups => Object.values(groups).flat())),
    sfx: new Set(Object.values(buildings)),
  };
  const result = { units, buildings, listed, missing: false };
  soundCatalogs.set(path, { mtimeMs, size, catalog: result });
  return result;
}

export const referenceFiles = {
  manual: 'units.json',
  units: 'units-merged.json',
  buildings: 'buildings.json',
  spells: 'spells.json',
  'hero-classes': 'hero-classes.json',
  'hero-races': 'hero-races.json',
  'hero-abilities': 'hero-abilities.json',
  'hero-skills': 'hero-skills.json',
  items: 'items.json',
  'tech-tree': 'tech-tree.json',
  combat: 'combat.json',
  campaign: 'campaign.json',
};

async function entries(directory) {
  try {
    return await readdir(directory, { withFileTypes: true });
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}

async function readJson(file) {
  return JSON.parse(await readFile(file, 'utf8'));
}

const taskFilename = /^(T\d+)-[A-Za-z0-9-]+\.md$/;
const maxMarkdownBytes = 256 * 1024;
export const taskCategories = ['Todo by user', 'Working', 'Open', 'Closed'];
const taskStatuses = new Set(['todo', 'in-progress', 'review', 'changes', 'blocked', 'done', 'retired']);

function taskValue(raw) {
  // A quoted value may contain a literal hash, including in owner instructions.
  const value = raw.replace(/"(?:\\.|[^"\\])*"|'(?:''|[^'])*'|#.*/g,
    match => match.startsWith('#') ? '' : match).trim();
  if (value.startsWith('"')) return JSON.parse(value);
  if (/^'.*'$/.test(value)) return value.slice(1, -1).replaceAll("''", "'");
  if (value.startsWith('[')) {
    if (!value.endsWith(']')) throw new Error('Unclosed list');
    const list = value.slice(1, -1).trim();
    return list ? list.split(',').map(item => item.trim()) : [];
  }
  if (value === 'true' || value === 'false') return value === 'true';
  return value;
}

async function readTask(root, name, id) {
  try {
    const source = await readMarkdownFile(join(root, name));
    return source === null ? null : parseTask(source, id);
  } catch (error) {
    if (error.code === 'ENOENT' || error.code === 'ELOOP') return null;
    if (error.code === 'EMARKDOWNLIMIT') return unreadableTask('Task file too large');
    return unreadableTask('Unable to read task file');
  }
}

async function readMarkdownFile(path) {
  const { O_RDONLY, O_NOFOLLOW = 0, O_NONBLOCK = 0 } = constants;
  // Windows lacks O_NOFOLLOW. Verify the opened file matches the entry inspected before open.
  const entry = O_NOFOLLOW ? null : await lstat(path, { bigint: true });
  if (entry && !entry.isFile()) return null;
  const file = await open(path, O_RDONLY | O_NOFOLLOW | O_NONBLOCK);
  try {
    const stat = await file.stat({ bigint: true });
    if (!stat.isFile() || (entry && (entry.dev !== stat.dev || entry.ino !== stat.ino))) return null;
    const tooLarge = () => Object.assign(new Error('Markdown file too large'), { code: 'EMARKDOWNLIMIT' });
    if (stat.size > maxMarkdownBytes) throw tooLarge();
    const chunks = [];
    let size = 0;
    for await (const chunk of file.createReadStream({ end: maxMarkdownBytes, autoClose: false })) {
      size += chunk.length;
      if (size > maxMarkdownBytes) throw tooLarge();
      chunks.push(chunk);
    }
    return Buffer.concat(chunks, size).toString('utf8');
  } finally {
    await file.close();
  }
}

function unreadableTask(error) {
  return { frontMatter: {}, body: '', error };
}

function parseFrontMatter(source) {
  const start = source.startsWith('\uFEFF') ? 1 : 0;
  const match = source.startsWith('---', start)
    ? /^\uFEFF?---[ \t]*\r?\n([\s\S]*?)^---[ \t]*(?:\r?\n|$)/my.exec(source)
    : null;
  const frontMatter = Object.create(null);
  let error;
  if (match) {
    for (const line of match[1].split(/\r?\n/)) {
      if (!line.trim() || line.trimStart().startsWith('#')) continue;
      const field = /^([a-z][a-z0-9_]*):[ \t]*(.*)$/i.exec(line);
      if (!field || Object.hasOwn(frontMatter, field[1])) {
        error = 'Malformed front matter';
        continue;
      }
      try {
        frontMatter[field[1]] = taskValue(field[2]);
      } catch {
        error = 'Malformed front matter';
      }
    }
  } else {
    error = 'Missing or unclosed front matter';
  }
  return { frontMatter, body: match ? source.slice(match[0].length) : source, error };
}

function parseTask(source, id) {
  const { frontMatter, body, error } = parseFrontMatter(source);
  if (frontMatter.id !== id || typeof frontMatter.title !== 'string' ||
      !frontMatter.title || !taskStatuses.has(frontMatter.status)) {
    return { frontMatter, body, error: error ?? 'Invalid or missing task metadata' };
  }
  return { frontMatter, body, error };
}

async function taskFiles(root) {
  return (await entries(root))
    .filter(file => file.isFile() && taskFilename.test(file.name))
    .map(file => ({ name: file.name, id: taskFilename.exec(file.name)[1] }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

function taskCategory({ status, waiting_on, needs_owner_approval }) {
  if (status === 'done' || status === 'retired') return 'Closed';
  if (waiting_on === 'owner' || (status === 'review' && needs_owner_approval === true)) return 'Todo by user';
  if (status === 'in-progress' || status === 'review') return 'Working';
  return 'Open';
}

export async function loadTasks(root) {
  const tasks = await Promise.all((await taskFiles(root)).map(async ({ name, id }) => {
    const task = await readTask(root, name, id);
    if (!task) return null;
    const { frontMatter, error } = task;
    const { title, status, implementer, depends_on, owner_action, needs_owner_approval, area } = frontMatter;
    const action = typeof owner_action === 'string' ? owner_action.trim() : '';
    return {
      id,
      title: typeof title === 'string' && title ? title : name.slice(0, -3),
      status: typeof status === 'string' ? status : '',
      category: taskCategory(frontMatter),
      implementer: typeof implementer === 'string' ? implementer : '',
      depends_on: Array.isArray(depends_on) ? depends_on : [],
      area: Array.isArray(area) ? area : [],
      owner_action: action || (status === 'review' && needs_owner_approval === true ? 'Review and approve' : ''),
      ...(error && { error }),
    };
  }));
  return tasks.filter(Boolean).sort((a, b) => taskCategories.indexOf(a.category) - taskCategories.indexOf(b.category) ||
    a.id.localeCompare(b.id, 'en', { numeric: true }));
}

export async function loadTask(root, id) {
  if (!/^T\d+$/.test(id)) return null;
  const file = (await taskFiles(root)).find(task => task.id === id);
  return file ? readTask(root, file.name, id) : null;
}

const knowledgeId = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

async function readKnowledge(root, id) {
  if (!knowledgeId.test(id)) return null;
  try {
    if (!(await lstat(root)).isDirectory()) return null;
    const source = await readMarkdownFile(join(root, id + '.md'));
    if (source === null) return null;
    const { frontMatter: { title, area, order, status, sections }, body, error } = parseFrontMatter(source);
    if (error || typeof title !== 'string' || !title.trim() || typeof area !== 'string' ||
        !area.trim() || typeof order !== 'string' || !/^\d+$/.test(order) ||
        !Number.isSafeInteger(Number(order)) || !['draft', 'reviewed'].includes(status)) return null;
    return { id, title, area, order: Number(order), status, body,
      ...(Array.isArray(sections) && { sections: sections.filter(section => typeof section === 'string') }) };
  } catch (error) {
    if (['ENOENT', 'ELOOP', 'EMARKDOWNLIMIT'].includes(error.code)) return null;
    throw error;
  }
}

export async function loadKnowledgeIndex(root) {
  const pages = await Promise.all((await entries(root))
    .filter(file => file.isFile() && file.name.endsWith('.md'))
    .map(file => readKnowledge(root, file.name.slice(0, -3))));
  return pages.filter(Boolean).map(({ body, ...page }) => page)
    .sort((a, b) => a.area.localeCompare(b.area, 'en') || a.order - b.order || a.id.localeCompare(b.id, 'en'));
}

function escapeText(value) {
  return value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
}

function escapeAttribute(value) {
  return escapeText(value).replaceAll('"', '&quot;').replaceAll("'", '&#39;');
}

function inlineMarkdown(text) {
  const tokens = /`([^`]+)`|\*\*([^*]+)\*\*|\*([^*]+)\*|\[([^\[\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)/g;
  let html = '';
  let end = 0;
  for (const match of text.matchAll(tokens)) {
    const [token, code, bold, emphasis, label, url] = match;
    html += escapeText(text.slice(end, match.index));
    if (code) html += '<code>' + escapeText(code) + '</code>';
    else if (bold) html += '<strong>' + escapeText(bold) + '</strong>';
    else if (emphasis) html += '<em>' + escapeText(emphasis) + '</em>';
    else if (/^(?:https?:\/\/|\/(?![/\\])|#)/i.test(url) && !/[\x00-\x1f\x7f\\]/.test(url)) {
      const rel = /^https?:/i.test(url) ? ' rel="noreferrer"' : '';
      html += '<a href="' + escapeAttribute(url) + '"' + rel + '>' + escapeText(label) + '</a>';
    } else html += escapeText(label);
    end = match.index + token.length;
  }
  return html + escapeText(text.slice(end));
}

// The renderer is the allow-list. Only these tags and attributes can be
// emitted. Source HTML is escaped, and link destinations are checked before insertion.
export function renderMarkdown(source) {
  const blocks = [];
  const headingIds = new Set();
  const nextSuffix = new Map();
  const headings = [];
  let paragraph = [];
  const lists = [];
  let itemText = [];
  let code;

  function flushItemText() {
    if (itemText.length) blocks.push('<li>' + inlineMarkdown(itemText.join(' ')));
    itemText = [];
  }

  function endItem() {
    flushItemText();
    blocks[blocks.length - 1] += '</li>';
  }

  function endList() {
    endItem();
    blocks.push('</' + lists.pop().tag + '>');
  }

  function flush() {
    if (paragraph.length) blocks.push('<p>' + inlineMarkdown(paragraph.join(' ')) + '</p>');
    paragraph = [];
    while (lists.length) endList();
  }

  const lines = source.split(/\r?\n/);
  const tableCells = line => line?.trim().match(/^\|(.+)\|$/)?.[1].split('|').map(cell => cell.trim());
  for (let index = 0; index < lines.length; index++) {
    const line = lines[index];
    if (/^\s*```/.test(line)) {
      flush();
      if (code) {
        blocks.push('<pre><code>' + escapeText(code.join('\n')) + '</code></pre>');
        code = undefined;
      } else code = [];
      continue;
    }
    if (code) {
      code.push(line);
      continue;
    }
    const heading = /^(#{1,6})\s+(\S.*)$/.exec(line);
    const item = /^( *)(?:([-+*])|(\d+)\.)\s+(\S.*)$/.exec(line);
    if (heading) {
      flush();
      const level = heading[1].length;
      const slug = heading[2].normalize('NFKD').toLowerCase().replace(/\p{M}/gu, '')
        .replace(/[^a-z0-9]+/g, '-').slice(0, 175).replace(/^-|-$/g, '');
      const base = 'section-' + (slug || 'heading');
      let id = base;
      let suffix = nextSuffix.get(base) ?? 2;
      while (headingIds.has(id)) id = base + '-' + suffix++;
      nextSuffix.set(base, suffix);
      headingIds.add(id);
      headings.push(id);
      blocks.push(`<h${level} id="${id}">${inlineMarkdown(heading[2])}</h${level}>`);
    } else if (item) {
      const [, indent, bullet, number, text] = item;
      const tag = bullet ? 'ul' : 'ol';
      if (!lists.length) flush();
      while (lists.length > 1 && indent.length < lists.at(-1).indent) endList();
      const current = lists.at(-1);
      const nested = current && indent.length >= current.indent + 2;
      if (nested) flushItemText();
      else if (current?.tag === tag) endItem();
      else if (current) endList();
      if (nested || current?.tag !== tag) {
        lists.push({ tag, indent: indent.length });
        const start = number && number !== '1' ? ' start="' + number + '"' : '';
        blocks.push('<' + tag + start + '>');
      }
      itemText = [text];
    } else if (!line.trim()) flush();
    else if (lists.length) itemText.push(line.trim());
    else {
      const cells = tableCells(line);
      const divider = cells && tableCells(lines[index + 1]);
      if (divider && divider.length === cells.length && divider.every(cell => /^:?-{3,}:?$/.test(cell))) {
        flush();
        const header = cells.map(cell => '<th scope="col">' + inlineMarkdown(cell) + '</th>').join('');
        let table = '<div class="table-wrap"><table><thead><tr>' + header + '</tr></thead><tbody>';
        index++;
        let row;
        while ((row = tableCells(lines[index + 1]))) {
          table += '<tr>' + cells.map((_, column) => '<td>' +
            inlineMarkdown(row[column] ?? '') + '</td>').join('') + '</tr>';
          index++;
        }
        blocks.push(table + '</tbody></table></div>');
      } else paragraph.push(line.trim());
    }
  }
  flush();
  if (code) blocks.push('<pre><code>' + escapeText(code.join('\n')) + '</code></pre>');
  return { html: blocks.join('\n'), headings };
}

export async function loadKnowledgePage(root, id) {
  const page = await readKnowledge(root, id);
  if (!page) return null;
  const { body, ...metadata } = page;
  return { ...metadata, ...renderMarkdown(body) };
}

async function records(root, directory) {
  const files = await entries(join(root, directory));
  return Promise.all(files
    .filter(file => file.isFile() && /^[a-z0-9-]+\.json$/.test(file.name))
    .sort((a, b) => a.name.localeCompare(b.name))
    .map(async file => {
      const path = directory + '/' + file.name;
      return { ...await readJson(join(root, path)), id: file.name.slice(0, -5), path };
    }));
}

async function entityRecords(root, directory, filename) {
  const folders = await entries(join(root, directory));
  const records = await Promise.all(folders
    .filter(folder => folder.isDirectory() && /^[a-z0-9-]+$/.test(folder.name))
    .sort((a, b) => a.name.localeCompare(b.name))
    .map(async ({ name: id }) => {
      const path = directory + '/' + id + '/' + filename;
      const file = join(root, path);
      try {
        if (!(await lstat(file)).isFile()) return null;
        return { ...await readJson(file), id, path };
      } catch (error) {
        if (error.code === 'ENOENT') return null;
        throw error;
      }
    }));
  return records.filter(Boolean);
}

export async function loadContent(root) {
  const [nestedRaces, worldEntries, maps, shared] = await Promise.all([
    entityRecords(root, 'races', 'race.json'), entries(join(root, 'world')),
    entityRecords(root, 'world/maps', 'map.json'),
    entityRecords(root, 'buildings/shared', 'building.json'),
  ]);
  const hasWorld = worldEntries.some(file => file.isFile() && file.name === 'world.json');
  // Existing v1 content roots still serve the legacy pages until migrated.
  const legacy = !nestedRaces.length && !hasWorld;
  const races = legacy ? await records(root, 'races') : nestedRaces;
  const worlds = hasWorld ? [{
    id: 'world', ...await readJson(join(root, 'world/world.json')), path: 'world/world.json',
  }] : legacy ? await records(root, 'worlds') : [];
  const units = (await Promise.all(races.map(async race => {
    const roster = legacy ? await records(root, 'units/' + race.id)
      : await entityRecords(root, 'races/' + race.id + '/units', 'unit.json');
    return roster.map(unit => ({ ...unit, race: race.id }));
  }))).flat();
  const buildings = (await Promise.all(races.map(async race =>
    (await entityRecords(root, 'races/' + race.id + '/buildings', 'building.json'))
      .map(building => ({ ...building, race: race.id }))))).flat();
  // ui/layout.json is the layout proposal (T117), not a HUD record.
  const ui = (await records(root, 'ui')).filter(record => record.id !== 'layout').map(record => ({ ...record, path: 'ui/' + record.id }));
  return { ...(ui.length ? { ui } : {}), races, units, worlds, maps, buildings: [...buildings, ...shared] };
}

export async function loadManualRows(root) {
  const groups = await readJson(join(root, referenceFiles.manual));
  if (!Array.isArray(groups)) throw new SyntaxError('Invalid reference rows');
  return groups.flatMap(group => Array.isArray(group.units)
    ? group.units.map(unit => ({ ...unit, race: group.race }))
    : [group]).map((row, manual_index) => ({ ...row, manual_index }));
}

export async function loadReference(root, key, manualIndex) {
  if (!Object.hasOwn(referenceFiles, key)) return null;
  let rows;
  try {
    rows = key === 'manual' ? await loadManualRows(root) : await readJson(join(root, referenceFiles[key]));
    if (key === 'combat') {
      if (!rows || typeof rows !== 'object' || Array.isArray(rows)) throw new SyntaxError('Invalid combat data');
      return { missing: false, rows: [], document: rows };
    }
    if (!Array.isArray(rows) || (['units', 'buildings'].includes(key) && rows.some(row =>
      !row || typeof row !== 'object' || Array.isArray(row)))) {
      throw new SyntaxError('Invalid reference rows');
    }
  } catch (error) {
    if (error.code === 'ENOENT') return { missing: true, rows: [] };
    if (['units', 'buildings', 'tech-tree', 'combat'].includes(key) && error instanceof SyntaxError) {
      return { missing: false, rows: [], readError: true, warning: `[${key}] Could not read ${referenceFiles[key]}: invalid data.` };
    }
    throw error;
  }
  if (key === 'manual') {
    const { rows: units, warning, readError } = await loadReference(root, 'units');
    const warnings = warning ? [warning] : [];
    const duplicateIndices = new Set();
    const matched = new Map();
    for (const [position, unit] of units.entries()) {
      for (const [race, entry] of Object.entries(unit?.manual_by_race ?? {})) {
        const index = entry?.manual_index;
        const row = Number.isInteger(index) ? rows[index] : undefined;
        if (row && row.name === entry.name && row.race === race) {
          if (matched.has(index)) duplicateIndices.add(index);
          else matched.set(index, { name: unit.name ?? entry.name, code: unit.code, position });
        }
      }
    }
    for (const index of duplicateIndices) {
      warnings.push(`[units] Ignored duplicate manual_index ${index} in units-merged.json.`);
    }
    const notices = warnings.length ? { warning: warnings.join(' ') } : {};
    if (manualIndex !== undefined) {
      const row = rows[manualIndex];
      return { ...notices, rows: row ? [row] : [], match: matched.get(manualIndex) };
    }
    return { ...notices, ...(readError && { readError }), missing: false, total: rows.length,
      rows: rows.filter(row => !matched.has(row.manual_index)) };
  }
  return { missing: false, rows };
}

export async function writeJson(directory, name, value) {
  await mkdir(directory, { recursive: true });
  const temporary = join(directory, '.tmp-' + randomUUID());
  try {
    await writeFile(temporary, JSON.stringify(value, null, 2) + '\n', { flag: 'wx' });
    await rename(temporary, join(directory, name));
  } finally {
    await unlink(temporary).catch(error => { if (error.code !== 'ENOENT') throw error; });
  }
}

export async function readFeedback(directory) {
  const files = await entries(directory);
  const comments = await Promise.all(files
    .filter(file => file.isFile() && /^[0-9a-f-]{36}\.json$/.test(file.name))
    .map(file => readJson(join(directory, file.name))));
  return comments.sort((a, b) => b.createdAt.localeCompare(a.createdAt));
}

export async function addFeedback(directory, { target, text, suggestion }) {
  const id = randomUUID();
  const timestamp = new Date().toISOString();
  const comment = { id, target, text, suggestion, status: 'pending', createdAt: timestamp, updatedAt: timestamp };
  await writeJson(directory, id + '.json', comment);
  return comment;
}
