import { readFile, readdir, realpath } from 'node:fs/promises';
import { join } from 'node:path';
import { loadKnowledgePage, renderMarkdown } from './files.js';

const idPattern = '[a-z0-9]+(?:-[a-z0-9]+)*';
const decisionFile = new RegExp('^(' + idPattern + ')\\.md$');
const knowledgeRef = new RegExp('^(' + idPattern + ')#([a-z0-9-]+)$');
const contentPath = /^[a-z0-9_-]+(?:\/[a-z0-9_-]+)*\/[a-z0-9_.-]+$/i;

function parseDecision(id, source) {
  const front = /^\uFEFF?---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/.exec(source);
  if (!front) return null;
  const fields = new Map(front[1].split(/\r?\n/).flatMap(line => {
    const field = /^([a-z]+):[ \t]*(.*?)\s*$/.exec(line);
    return field ? [[field[1], field[2]]] : [];
  }));
  const title = fields.get('title')?.replace(/^(['"])(.*)\1$/, '$2');
  const status = fields.get('status');
  const date = fields.get('date') ?? '';
  if (!title || !['open', 'decided'].includes(status)) return null;
  const list = key => /^\[(.*)\]$/.exec(fields.get(key))?.[1].split(',')
    .map(value => value.trim().replace(/^(['"])(.*)\1$/, '$2')).filter(Boolean) ?? [];
  return {
    id, title, status, date: /^\d{4}-\d{2}-\d{2}$/.test(date) ? date : '',
    knowledge: list('knowledge').filter(value => knowledgeRef.test(value)),
    affects: list('affects').filter(value => contentPath.test(value) && !/\/(?:\.|\.\.)$/.test(value)),
    html: renderMarkdown(source.slice(front[0].length)).html,
  };
}

async function loadDecisions(content) {
  try {
    const directory = join(await realpath(content), 'design', 'decisions');
    if (await realpath(directory) !== directory) return [];
    const files = await readdir(directory, { withFileTypes: true });
    const records = await Promise.all(files.flatMap(entry => {
      const match = entry.isFile() && decisionFile.exec(entry.name);
      return match ? [readFile(join(directory, entry.name), 'utf8').then(source => parseDecision(match[1], source))] : [];
    }));
    return records.filter(Boolean).sort((a, b) =>
      b.date.localeCompare(a.date) || a.title.localeCompare(b.title, 'en') || a.id.localeCompare(b.id));
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}

// Match only the heading and list markup emitted by renderMarkdown.
const questionMarkup = /<h([1-6]) id="([a-z0-9-]+)">([^\n]*)<\/h\1>|<(ul|ol)(?: start="\d+")?>|<\/(?:ul|ol)>|<li>([^\n]*)/g;

function visitQuestions(html, visit) {
  let section;
  let count = 0;
  let depth = 0;
  return html.replace(questionMarkup, (markup, level, anchor, heading, list, item) => {
    if (level) {
      section = /^section-open-questions(?:-|$)/.test(anchor) ? anchor : undefined;
      count = 0;
      return visit(markup, anchor, heading, false);
    }
    if (list) depth++;
    else if (item === undefined) depth--;
    else if (section && depth === 1) {
      const anchor = section.replace(/^section-/, 'question-') + '-' + ++count;
      return visit(markup, anchor, item.replace(/<\/li>$/, ''), true);
    }
    return markup;
  });
}

function questionText(html) {
  const entities = { amp: '&', lt: '<', gt: '>', quot: '"' };
  return html.replace(/<[^>]+>/g, '').replace(/&(amp|lt|gt|quot);/g, (_, name) => entities[name]);
}

function withBadges(page, decisions, escapeText) {
  const byAnchor = new Map();
  for (const decision of decisions) {
    for (const reference of decision.knowledge) {
      const [id, anchor] = reference.split('#');
      if (id !== page.id) continue;
      if (!byAnchor.has(anchor)) byAnchor.set(anchor, []);
      byAnchor.get(anchor).push(decision);
    }
  }
  const html = visitQuestions(page.html, (markup, anchor, label, item) => {
    const linked = byAnchor.get(anchor) ?? [];
    const badges = linked.map(({ id, status, title }) =>
      ` <a class="badge-${status}" href="/design/decisions/${id}">${status === 'decided' ? 'Decided' : 'Open'}: ${escapeText(title)}</a>`).join('')
      || (item ? ' <span class="badge-open">Open</span>' : '');
    if (!item) return badges ? markup + '<p>' + badges + '</p>' : markup;
    return '<li id="' + anchor + '">' + label + badges + (markup.endsWith('</li>') ? '</li>' : '');
  });
  return { ...page, html };
}

export async function decisionsRoute(pathname, { content, knowledge, response, json, escapeText }) {
  if (pathname.startsWith('/api/knowledge/')) {
    const page = await loadKnowledgePage(knowledge, pathname.slice('/api/knowledge/'.length));
    json(response, page ? 200 : 404, page ? withBadges(page, await loadDecisions(content), escapeText)
      : { error: 'Knowledge page not found' });
    return true;
  }
  const match = /^\/api\/decisions(?:\/([a-z0-9-]+))?$/.exec(pathname);
  if (!match) return false;
  const decisions = await loadDecisions(content);
  if (!match[1]) {
    json(response, 200, decisions);
    return true;
  }
  const record = decisions.find(decision => decision.id === match[1]);
  if (!record) {
    json(response, 404, { error: 'Decision not found' });
    return true;
  }
  const questions = await Promise.all(record.knowledge.map(async reference => {
    const [id, anchor] = reference.split('#');
    const page = await loadKnowledgePage(knowledge, id);
    let question;
    if (page) visitQuestions(page.html, (markup, target, label) => {
      if (target === anchor) question = questionText(label);
      return markup;
    });
    if (!question) return { label: reference, href: null };
    return {
      label: page.title + ' · ' + question,
      href: '/guide/' + id + '#' + anchor,
    };
  }));
  json(response, 200, { ...record, questions });
  return true;
}
