// A Hub of its own for a test, with a stand-in for Orca and one unit, the Archer.
import { spawn } from 'node:child_process';
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { addFile, createArt, readArt } from '../server/art.js';

const hub = fileURLToPath(new URL('../', import.meta.url));

export async function hubServer(t, env = {}) {
  const root = await mkdtemp(join(tmpdir(), 'hub-runs-'));
  const content = join(root, 'content');
  const media = join(root, 'media');
  await mkdir(join(content, 'art'), { recursive: true });
  for (const kind of ['unit', 'building']) await cp(join(hub, '../content/art', kind + '-standard.json'), join(content, 'art', kind + '-standard.json'));
  await cp(join(hub, 'e2e/fake-orca.cjs'), join(root, 'orca.cjs'));
  const setState = state => writeFile(join(root, 'state.json'), JSON.stringify(state));
  await setState({ agents: [] });
  await createArt(content, { race: 'wood-elves', unit: 'archer', name: 'Archer' });
  const server = spawn(process.execPath, ['server/index.js'], { cwd: hub, stdio: ['ignore', 'pipe', 'ignore'],
    env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0', HUB_CONTENT_DIR: content, HUB_ART_MEDIA_DIR: media, HUB_TASKS_DIR: join(root, 'tasks'),
      HUB_STATE_DIR: join(root, 'hub-state'), HUB_PREVIEW_WARM: '0', ORCA_BIN: join(root, 'orca.cjs'), ...env } });
  t.after(async () => { server.kill(); await rm(root, { recursive: true, force: true }); });
  let origin;
  for await (const line of createInterface({ input: server.stdout })) {
    const port = /:(\d+)$/.exec(line)?.[1];
    if (port) { origin = 'http://127.0.0.1:' + port; break; }
  }
  let cookie = '';
  const call = async (path, input, headers = {}) => {
    const response = await fetch(origin + path, { headers: { 'Content-Type': 'application/json', cookie, ...headers },
      ...(input ? { method: 'POST', body: JSON.stringify(input) } : {}) });
    return { status: response.status, data: await response.json(), cookie: response.headers.get('set-cookie') };
  };
  const pair = async () => {
    const { data } = await call('/api/devices/code', {});
    cookie = (await call('/api/devices/pair', { code: data.code })).cookie.split(';')[0];
  };
  const add = (key, name = 'sheet.png') => addFile({ content, media }, { race: 'wood-elves', unit: 'archer',
    stage: key.split('/')[0], slot: key.split('/')[1], name, data: Buffer.from(key) });
  const calls = async verb => (await readFile(join(root, 'calls.jsonl'), 'utf8').catch(() => '')).split('\n').filter(Boolean).map(line => JSON.parse(line)).filter(args => args[1] === verb);
  const finish = async () => {
    const { agents } = JSON.parse(await readFile(join(root, 'state.json'), 'utf8'));
    await setState({ agents: agents.map(agent => ({ ...agent, state: 'done' })) });
  };
  return { root, content, call, pair, add, calls, setState, finish, art: () => readArt(content, { race: 'wood-elves', unit: 'archer' }) };
}
