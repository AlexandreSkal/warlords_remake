import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { request } from 'node:http';
import { hostname, networkInterfaces } from 'node:os';
import { createInterface } from 'node:readline';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

test('the Hub requires an allowed Host before dispatching requests', { timeout: 10_000 }, async t => {
  const server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
    env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0', HUB_ALLOWED_HOSTS: ' hub.test, STUDIO.test ' },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const lines = createInterface({ input: server.stdout });
  t.after(async () => {
    lines.close();
    if (server.exitCode !== null) return;
    const exited = once(server, 'exit');
    server.kill();
    await exited;
  });
  const [line] = await once(lines, 'line', { signal: AbortSignal.timeout(5_000) });
  const port = Number(/127\.0\.0\.1:(\d+)$/.exec(line)[1]);
  const status = (host, path = '/') => new Promise((resolve, reject) => {
    const req = request({ hostname: '127.0.0.1', port, path, setHost: false,
      headers: host === undefined ? {} : { Host: host } }, response => {
      response.resume();
      resolve(response.statusCode);
    });
    req.on('error', reject);
    req.end();
  });

  for (const host of ['evil.example', '', undefined, '127.0.0.2', 'localhost:bad', 'localhost, hub.test']) {
    for (const path of ['/', '/api/comparisons', '/api/content-file', '/missing-route']) {
      assert.equal(await status(host, path), 421, `${JSON.stringify(host)} at ${path}`);
    }
  }
  const addresses = Object.values(networkInterfaces()).flat()
    .filter(({ family, internal }) => family === 'IPv4' && !internal)
    .map(({ address }) => address);
  for (const host of ['localhost', '127.0.0.1', hostname(), `${hostname()}.local`, ...addresses, 'HUB.test', 'studio.test']) {
    assert.equal(await status(host), 200, host);
    assert.equal(await status(`${host}:${port}`), 200, host);
  }
});
