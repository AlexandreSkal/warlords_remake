import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { cp, mkdtemp, rm } from 'node:fs/promises';
import { get } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { after, before, test } from 'node:test';
import { fileURLToPath } from 'node:url';

let root;
let server;
let origin;

before(async () => {
  root = await mkdtemp(join(tmpdir(), 'warlords-knowledge-'));
  await cp(new URL('./fixtures/knowledge/', import.meta.url), root, { recursive: true });
  server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
    env: {
      ...process.env,
      HUB_HOST: '127.0.0.1',
      HUB_PORT: '0',
      HUB_CONTENT_DIR: root,
      HUB_TASKS_DIR: join(root, 'tasks'),
    },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const [line] = await once(createInterface({ input: server.stdout }), 'line', {
    signal: AbortSignal.timeout(5000),
  });
  assert.match(line, /^Warlords Hub listening on 127\.0\.0\.1:\d+$/);
  origin = 'http://' + line.split(' ').at(-1);
});

after(async () => {
  if (server?.pid && server.exitCode === null) {
    const exited = once(server, 'exit');
    server.kill();
    await exited;
  }
  if (root) await rm(root, { recursive: true, force: true });
});

test('knowledge index orders pages by area and numeric order and parses front matter', async () => {
  const response = await fetch(origin + '/api/knowledge');
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), [
    { id: 'vision', title: 'Vision', area: 'Foundations', order: 20, status: 'reviewed' },
    { id: 'z-economy', title: 'Economy: supply #1', area: 'Systems', order: 2, status: 'draft' },
    { id: 'a-combat', title: 'Combat', area: 'Systems', order: 10, status: 'reviewed' },
  ]);
});

test('knowledge details render safe Markdown and expose unique heading anchors', async () => {
  const response = await fetch(origin + '/api/knowledge/z-economy');
  assert.equal(response.status, 200);
  const { title, html } = await response.json();
  assert.equal(title, 'Economy: supply #1');
  assert.match(html, /<h2 id="section-supply-trade">Supply &amp; trade<\/h2>/);
  assert.match(html, /<h2 id="section-supply-trade-2">/);
  assert.match(html, /<strong>resources<\/strong>/);
  assert.match(html, /<a href="https:\/\/example.org\/guide" rel="noreferrer">Reference<\/a>/);
  assert.match(html, /href="https:\/\/example.org\/&quot;quoted&quot;"/);
  assert.doesNotMatch(html, /<\/?script\b|href="javascript:/i);
  for (const id of ['missing', 'z-economy.md', '..%2foutside', '..%5coutside', '..%252foutside']) {
    assert.equal((await fetch(origin + '/api/knowledge/' + id)).status, 404, id);
  }
  // Send the original request target without the normalization done by fetch.
  const raw = await new Promise((resolve, reject) => {
    get(origin, { path: '/api/knowledge/%2e%2e/tasks' }, response => {
      response.resume();
      resolve(response.statusCode);
    }).on('error', reject);
  });
  assert.equal(raw, 404);
});

test('feedback accepts existing page and heading targets and rejects unknown headings', async () => {
  async function post(field) {
    return fetch(origin + '/api/feedback', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ target: { path: 'knowledge/z-economy.md', field }, text: 'Check supply costs.' }),
    });
  }
  for (const field of ['section-supply-trade-2', null]) {
    const response = await post(field);
    assert.equal(response.status, 201);
    assert.deepEqual((await response.json()).target, { path: 'knowledge/z-economy.md', field });
  }
  assert.equal((await post('unknown-heading')).status, 400);
  const comments = await (await fetch(origin + '/api/feedback')).json();
  assert.equal(comments.length, 2);
});

test('the Hub links to Game structure and serves valid knowledge page URLs', async () => {
  for (const path of ['/knowledge', '/knowledge/z-economy']) {
    const response = await fetch(origin + path);
    assert.equal(response.status, 200);
    assert.match(await response.text(), /<nav class="main-nav"[^>]*>(?:(?!<\/nav>)[\s\S])*href="\/knowledge">Game structure<\/a>/);
  }
  assert.equal((await fetch(origin + '/knowledge/missing')).status, 404);
});

test('task details render the same safe Markdown as knowledge pages', async () => {
  const response = await fetch(origin + '/tasks/T021');
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /<h2 id="section-acceptance">Acceptance<\/h2>/);
  assert.match(html, /<li><strong>Confirm<\/strong> the <a href="https:\/\/example.org\/docs" rel="noreferrer">documentation<\/a>\.<\/li>/);
  assert.doesNotMatch(html, /<script>fixture|href="javascript:/i);
});

test('Markdown list items keep continuation lines and indented sublists', async () => {
  const response = await fetch(origin + '/api/knowledge/z-economy');
  const { html } = await response.json();
  assert.match(html.replace(/\n/g, ''), /<ol start="2"><li>Gather supplies across two lines<ul><li>Scout first<\/li><li>Send workers<\/li><\/ul><\/li><li>Return to base<\/li><\/ol>/);
});

test('task details show simple Markdown tables with column headings', async () => {
  const response = await fetch(origin + '/tasks/T021');
  assert.ok((await response.text()).includes(
    '<div class="table-wrap"><table><thead><tr><th scope="col">Status</th><th scope="col">Board group</th></tr></thead><tbody><tr><td><code>todo</code></td><td>Open</td></tr><tr><td><code>done</code></td><td>Closed</td></tr></tbody></table></div>',
  ));
});

test('raw HTML lines render as escaped prose, and unsafe links and code stay inert', async () => {
  const response = await fetch(origin + '/api/knowledge/z-economy');
  const { html } = await response.json();
  assert.match(html, /<p>&lt;img src=x onerror=alert\(1\)&gt;<\/p>/);
  assert.match(html, /<h1 id="section-script">&lt;script&gt;<\/h1>/);
  assert.match(html, /<pre><code>&lt;script&gt;unclosed&lt;\/script&gt;\n?<\/code><\/pre>/);
  assert.match(html, /href="https:\/\/example.org\/&quot;quoted&quot;" rel="noreferrer"/);
  assert.match(html, /<a href="#section-script">Jump<\/a>/);
  for (const label of ['Protocol relative', 'Backslash', 'Mixed case', 'Entity scheme', 'Data']) {
    assert.ok(html.includes('<li>' + label + '</li>'), label);
  }
  assert.doesNotMatch(html, /<img\b|<script\b/i);
});
