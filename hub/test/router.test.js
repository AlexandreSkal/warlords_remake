import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { once } from 'node:events';
import { get } from 'node:http';
import { createInterface } from 'node:readline';
import { after, before, describe, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { matchRoute } from '../public/router.js';
import { routes } from '../public/routes.js';

const paths = {
  '/': 'home',
  '/design': 'design',
  '/design/races': 'legacy-races',
  '/design/races/rangers': 'legacy-race',
  '/design/races/rangers/scout': 'legacy-unit',
  '/levels': 'levels',
  '/levels/frontier': 'levels',
  '/models': 'models',
  '/models/rangers': 'models',
  '/models/rangers/scout': 'models',
  '/knowledge': 'knowledge',
  '/knowledge/patrol': 'knowledge',
  '/tasks': 'legacy-tasks',
  '/tasks/T101': 'legacy-tasks',
  '/tasks/invalid': 'missing',
  '/reference': 'reference',
  '/reference/units': 'reference',
  '/reference/units/0': 'reference',
  '/reference/units/SCTR': 'reference-record',
  '/reference/spells/air/7': 'reference-record',
  '/design/vision': 'vision',
  '/design/decisions': 'decisions',
  '/design/decisions/resources': 'decisions',
  '/races': 'races',
  '/races/rangers': 'race',
  '/races/rangers/units/scout': 'unit',
  '/races/rangers/buildings/hall': 'building',
  '/races/rangers/tech-tree': 'tech-tree',
  '/races/rangers/hero': 'race-hero',
  '/heroes': 'heroes',
  '/heroes/professions/warrior': 'profession',
  '/heroes/classes/warden': 'hero-class',
  '/heroes/abilities/rally': 'ability',
  '/heroes/skills/leadership': 'skill',
  '/heroes/items': 'items',
  '/heroes/items/compass': 'item',
  '/magic': 'magic',
  '/magic/air': 'school',
  '/magic/air/spells/gust': 'spell',
  '/world': 'world',
  '/world/frontier': 'world',
  '/world/campaign': 'campaign',
  '/world/maps/valley': 'map',
  '/world/frontier/maps/valley': 'map',
  '/world/neutral': 'neutral',
  '/world/neutral/units/wolf': 'neutral',
  '/world/neutral/objects/mine': 'neutral',
  '/systems': 'legacy-systems',
  '/systems/combat': 'legacy-systems',
  '/game/mechanics': 'mechanics-map',
  '/game/effects': 'effects',
  '/mechanics': 'legacy-systems',
  '/mechanics/economy': 'legacy-systems',
  '/mechanics/combat': 'legacy-systems',
  '/mechanics/progression': 'legacy-systems',
  '/mechanics/morale-aura': 'mechanic-entry',
  '/mechanics/ai/extra': 'missing',
  '/attributes/command-skill': 'attribute',
  '/attributes/Bad': 'missing',
  '/balance': 'balance',
  '/attributes': 'legacy-attributes',
  '/production': 'production',
  '/production/tasks': 'tasks',
  '/production/tasks/T101': 'tasks',
  '/production/feedback': 'feedback',
  '/production/playtests': 'playtests',
  '/production/playtests/skirmish': 'playtests',
  '/production/assets': 'assets',
  '/production/changes': 'pending-changes',
  '/edit/mechanics/conversion': 'edit-record',
  '/edit/balance/units/knight': 'edit-record',
  '/edit/attributes/command': 'edit-record',
  '/edit/races/humans': 'missing',
  '/edit/mechanics/Bad': 'missing',
  '/guide': 'guide',
  '/guide/patrol': 'guide',
  '/systems/ai': 'missing',
  '/world/neutral/maps/valley': 'missing',
  '/races/rangers/units/scout/stats': 'missing',
};

test('old and new Hub URLs resolve to page IDs', () => {
  for (const [path, id] of Object.entries(paths)) {
    assert.equal(matchRoute(path).id, id, path);
    assert.equal(matchRoute(path === '/' ? path : path + '/').id, id, path + '/');
  }
});

test('route parameters preserve IDs and the reference index', () => {
  assert.deepEqual(matchRoute('/races/rangers/units/scout').params, { race: 'rangers', unit: 'scout' });
  assert.deepEqual(matchRoute('/reference/units/0').params, { dataset: 'units', index: '0' });
  assert.deepEqual(matchRoute('/world/maps/valley').params, { world: undefined, map: 'valley' });
  assert.deepEqual(matchRoute('/world/frontier/maps/valley').params, { world: 'frontier', map: 'valley' });
  assert.deepEqual(matchRoute('/reference/spells/air/7').params, { dataset: 'spells', key: 'air/7' });
  assert.deepEqual(matchRoute('/edit/balance/units/knight').params, { folder: 'balance/units', id: 'knight' });
});

test('every page route has a default renderer and legacy redirects declare their destination', async () => {
  const legacy = new Set(['design', 'legacy-races', 'legacy-race', 'legacy-unit', 'levels',
    'models', 'knowledge', 'legacy-tasks', 'production', 'legacy-systems', 'legacy-attributes']);
  for (const [id, , redirect] of routes) {
    assert.equal(typeof redirect === 'function', legacy.has(id), id);
    if (redirect) continue;
    const source = await readFile(new URL('../public/pages/' + id + '.js', import.meta.url), 'utf8');
    assert.match(source, /export default/, id);
  }
});

describe('Hub delivery', () => {
  let server;
  let origin;

  before(async () => {
    server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
      env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0' },
      stdio: ['ignore', 'pipe', 'inherit'],
    });
    const lines = createInterface({ input: server.stdout });
    try {
      const [line] = await once(lines, 'line', { signal: AbortSignal.timeout(5000) });
      assert.match(line, /^Warlords Hub listening on 127\.0\.0\.1:\d+$/);
      origin = 'http://' + line.split(' ').at(-1);
    } finally {
      lines.close();
      server.stdout.resume();
    }
  });

  after(async () => {
    if (server?.pid && server.exitCode === null) {
      const exited = once(server, 'exit');
      server.kill();
      await exited;
    }
  });

  test('brand previews serve only the six reviewed SVG paths', async () => {
    for (const name of ['logo', 'mark', 'favicon', 'variants/banner', 'variants/crown', 'variants/stacked']) {
      const response = await fetch(origin + '/brand/' + name + '.svg');
      assert.equal(response.status, 200, name);
      assert.match(response.headers.get('content-type'), /^image\/svg\+xml/);
      assert.match(await response.text(), /^<svg /);
    }
    for (const name of ['', 'README.md', 'variants/', 'unknown.svg', 'logo%2esvg']) {
      const response = await fetch(origin + '/brand/' + name);
      assert.equal(response.status, 404, name);
    }
  });

  test('root and nested client modules are served as UTF-8 JavaScript', async () => {
    for (const path of ['/bootstrap.js', '/pages/building.js', '/components/panel.js']) {
      const response = await fetch(origin + path);
      assert.equal(response.status, 200, path);
      assert.equal(response.headers.get('content-type'), 'text/javascript; charset=utf-8', path);
      await response.arrayBuffer();
    }
  });

  test('module requests reject traversal and unknown files', async () => {
    for (const path of ['/pages/../reference.js', '/components/%2e%2e/reference.js',
      '/pages/building%2ejs', '/pages/missing.js', '/server/index.js']) {
      // Send the request target verbatim so the client does not normalize it.
      const status = await new Promise((resolve, reject) => {
        get(origin, { path }, response => {
          response.resume();
          resolve(response.statusCode);
        }).on('error', reject);
      });
      assert.equal(status, 404, path);
    }
  });

  test('known direct URLs serve the modular shell and unknown URLs return 404', async () => {
    for (const path of ['/races/rangers/buildings/hall', '/reference/spells/air/7']) {
      const response = await fetch(origin + path);
      assert.equal(response.status, 200, path);
      assert.equal(response.headers.get('content-type'), 'text/html; charset=utf-8', path);
      assert.match(await response.text(), /<script type="module" src="\/bootstrap\.js"><\/script>/);
    }
    for (const path of ['/mechanics/ai/extra', '/design/missing', '/reference/units/0/extra/path']) {
      assert.equal((await fetch(origin + path)).status, 404, path);
    }
  });
});
