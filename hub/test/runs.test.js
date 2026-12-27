import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { addFile, approveVersion, createArt, readArt } from '../server/art.js';
import { buildPrompt } from '../server/art-flow.js';
import { isHome } from '../server/devices.js';
import { buildEffectPrompt, buildVfxPrompt } from '../server/vfx.js';

const hub = fileURLToPath(new URL('../', import.meta.url));

async function setup(t, env = {}) {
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
const archer = { race: 'wood-elves', unit: 'archer' };
const promptOf = args => args[args.indexOf('--prompt') + 1];

test('only a paired device starts a run', async t => {
  const { call, pair, calls, root } = await setup(t);
  assert.equal((await call('/api/runs', { ...archer, stage: 'options' })).status, 401);
  assert.equal((await call('/api/devices/code', {}, { 'x-forwarded-for': '192.168.0.9' })).status, 403);
  assert.equal((await call('/api/devices/pair', { code: '12345678' })).status, 409);
  await call('/api/devices/code', {});
  for (let index = 0; index < 10; index += 1) assert.equal((await call('/api/devices/pair', { code: 'x' })).status, 403);
  assert.equal((await call('/api/devices/pair', { code: 'x' })).status, 409, 'the code dies after ten wrong tries');
  assert.equal((await calls('launch')).length, 0);
  await pair();
  assert.equal((await call('/api/runs', { ...archer, stage: 'options' })).status, 201);
  const stored = await readFile(join(root, 'hub-state/devices.json'), 'utf8');
  assert.match(stored, /"hash": "[0-9a-f]{64}"/);
  assert.equal((await call('/api/runs', { ...archer, stage: 'options' }, { cookie: 'hub_device=' + 'a'.repeat(43) })).status, 401);
});

test('the flow goes from three concepts to the animation, one press at a time', async t => {
  const { call, pair, add, calls, finish, art, content } = await setup(t);
  await pair();
  const flow = async () => (await call('/api/flow/wood-elves/archer')).data;
  const press = async input => {
    const answer = await call('/api/runs', { ...archer, ...input });
    assert.equal(answer.status, 201, answer.data.error);
    await finish();
    await new Promise(resolve => setTimeout(resolve, 5));
    return promptOf((await calls('launch')).at(-1));
  };
  assert.deepEqual((await flow()).action, { type: 'launch', stage: 'options', label: 'Create three concepts' });
  const first = await press({ stage: 'options' });
  assert.match(first, /^Archer \(wood-elves\): create three concepts/);
  assert.match(first, /content\/art\/wood-elves\/archer/);

  await add('concept/option-a');
  await add('concept/option-c');
  let now = await flow();
  assert.equal(now.action.type, 'launch', 'one option is still missing');
  await approveVersion(content, { ...archer, stage: 'concept', slot: 'option-a', version: 'v001' });
  now = await flow();
  assert.equal(now.action.type, 'pick', 'the owner chose already');
  assert.deepEqual(now.action.options.map(option => option.title), ['Option A', 'Option C']);

  await add('concept/option-b');
  now = await flow();
  assert.equal(now.action.type, 'pick');
  assert.deepEqual(now.action.options.map(option => option.title), ['Option A', 'Option B', 'Option C']);
  assert.equal(now.action.redo.stage, 'options');
  assert.equal((await call('/api/runs', { ...archer, stage: 'concept', option: 'concept/option-z' })).status, 400);
  assert.equal((await call('/api/runs', { ...archer, stage: 'views' })).status, 409, 'no stage is skipped');
  assert.equal((await call('/api/runs', { ...archer, stage: 'options', redo: true })).status, 400, 'a redo says why');
  assert.match(await press({ stage: 'options', redo: true, note: 'Too clean, more forest' }), /Too clean, more forest/);
  assert.match(await press({ stage: 'concept', option: 'concept/option-b' }), /picked `concept\/option-b@v001`/);
  assert.equal((await art()).slots['concept/option-b'].approved, 'v001');

  await add('concept/character');
  now = await flow();
  assert.equal(now.action.type, 'approve');
  assert.equal(now.action.label, 'Approve and make the views');
  assert.equal((await call('/api/runs', { ...archer, stage: 'views', version: 'v009' })).status, 409, 'only what is on the screen is approved');
  await press({ stage: 'views', version: 'v001' });
  assert.equal((await art()).slots['concept/character'].approved, 'v001');

  await add('concept/body');
  await add('views/body');
  assert.equal((await flow()).action.label, 'Approve and make the 3D model');
  await press({ stage: 'model' });
  assert.equal((await art()).slots['views/body'].approved, 'v001', 'going on accepts what was shown');
  await add('model/body', 'a.glb');
  await add('model/light', 'a.glb');
  await press({ stage: 'rig' });
  await add('rig/body', 'a.glb');
  await add('model/assembled', 'a.glb');
  await press({ stage: 'animation' });
  assert.equal((await art()).slots['model/assembled'].approved, null, 'that one is approved in the game');
  for (const clip of ['idle', 'walk', 'attack', 'death']) await add('animation/' + clip, 'a.mp4');
  now = await flow();
  assert.deepEqual([now.action.type, now.action.stage, now.action.label, now.action.redo.stage], ['launch', 'game', 'Approve and add it to Unreal', 'animation']);
  const orders = await press({ stage: 'game' });
  assert.match(orders, /ue_unit_audit\.py/);
  const steps = (await art()).steps;
  assert.equal((await art()).slots['animation/walk'].approved, 'v001');
  assert.equal(steps.animation.by, 'owner', 'going on marks the steps before (T371)');
  assert.equal(steps.unreal, undefined);
  await add('model/assembled', 'in-game.png');
  assert.equal((await flow()).action.type, 'launch', 'it is not in the Unreal audit yet');
});

test('a building goes through the same flow with its own stages and orders (T229)', async t => {
  const { call, pair, content, root, calls, finish } = await setup(t);
  await pair();
  const hall = { race: 'wood-elves', unit: 'hall' };
  await createArt(content, { ...hall, name: 'Hall', kind: 'building' });
  const add = (key, name = 'sheet.png') => addFile({ content, media: join(root, 'media') }, { ...hall,
    stage: key.split('/')[0], slot: key.split('/')[1], name, data: Buffer.from(key) });
  const flow = async () => (await call('/api/flow/wood-elves/hall')).data;
  const press = async input => {
    const answer = await call('/api/runs', { ...hall, ...input });
    assert.equal(answer.status, 201, answer.data.error);
    await finish();
    await new Promise(resolve => setTimeout(resolve, 5));
    const prompt = promptOf((await calls('launch')).at(-1));
    assert.match(prompt, /\(a building\)/);
    assert.match(prompt, /section 0, "Buildings"/);
    assert.doesNotMatch(prompt, /T-pose|skeleton|gear/);
    return prompt;
  };
  assert.deepEqual((await flow()).stages.map(stage => stage.id), ['options', 'concept', 'views', 'model', 'animation', 'game']);
  assert.match(await press({ stage: 'options' }), /scale guide/);
  for (const letter of 'abc') await add('concept/option-' + letter);
  await press({ stage: 'concept', option: 'concept/option-a' });
  await add('concept/character');
  assert.equal((await flow()).action.label, 'Approve and make the sides and stages');
  assert.match(await press({ stage: 'views', version: 'v001' }), /`concept\/stage-1`/);
  await add('views/body');
  assert.equal((await flow()).action.stage, 'views', 'the construction stages are missing');
  for (const key of ['concept/stage-1', 'concept/stage-2', 'views/stage-1', 'views/stage-2']) await add(key);
  assert.match(await press({ stage: 'views', redo: true, note: 'Keep the bricks' }), /Keep the bricks/);
  assert.equal((await flow()).action.label, 'Approve and make the 3D model');
  assert.match(await press({ stage: 'model' }), /`model\/stage-1`/);
  const art = await readArt(content, hall);
  for (const key of ['views/body', 'concept/stage-1', 'views/stage-2']) assert.equal(art.slots[key].approved, 'v001', key);
  for (const slot of ['body', 'light', 'stage-1', 'stage-2']) await add('model/' + slot, 'a.glb');
  assert.equal((await flow()).action.label, 'Approve and make the construction animation');
  assert.match(await press({ stage: 'animation' }), /`animation\/construction`/);
  await add('animation/construction', 'a.mp4');
  assert.equal((await flow()).action.label, 'Approve and add it to Unreal');
  assert.match(await press({ stage: 'game' }), /import_building\.py/);
  await add('model/assembled', 'preview.png');
  assert.equal((await flow()).action.type, 'launch', 'a picture from Blender is not the game');
  await add('model/assembled', 'in-game.png');
  const now = await flow();
  assert.deepEqual([now.action.type, now.action.version, now.action.redo.stage], ['finish', 'v002', 'game']);
  assert.equal((await call('/api/flow/wood-elves/hall/finish', { version: 'v001' })).status, 409, 'only what is on the screen');
  assert.equal((await call('/api/runs', { ...hall, stage: 'game' })).status, 409, 'nothing is left to make');
  assert.equal((await call('/api/flow/wood-elves/hall/finish', { version: 'v002' }, { cookie: '' })).status, 401);
  const before = (await calls('launch')).length;
  const done = await call('/api/flow/wood-elves/hall/finish', { version: 'v002' });
  assert.equal(done.status, 200, done.data.error);
  assert.equal((await calls('launch')).length, before, 'approving starts nothing');
  assert.equal((await readArt(content, hall)).slots['model/assembled'].approved, 'v002');
  assert.equal((await call('/api/art-steps/wood-elves/hall')).data.done, 8);
  const end = await flow();
  assert.deepEqual([end.action.type, end.action.redo.stage, end.stages.at(-1).state], ['end', 'game', 'done']);
});

test('the three concepts are faithful, our style and modern, from one list of details (T233)', async t => {
  const { content } = await setup(t);
  const unit = await readArt(content, archer);
  for (const art of [unit, { ...unit, kind: 'building' }]) {
    const first = buildPrompt(art, { stage: 'options' });
    assert.match(first, /`concept\/option-a`, "Fiel"/);
    assert.match(first, /`concept\/option-b`, "Nosso estilo"/);
    assert.match(first, /`concept\/option-c`, "Moderna"/);
    assert.match(first, /art\/concepts\/wood-elves\/archer\/wbc2-details\.md/);
    assert.doesNotMatch(first, /clearly different/);
    const again = buildPrompt(art, { stage: 'options', redo: true, note: 'Shoulder pads are missing' });
    assert.match(again, /same three roles/);
    assert.doesNotMatch(again, /do not repeat the same idea/);
    assert.match(buildPrompt(art, { stage: 'concept', option: 'concept/option-a@v001' }), /wbc2-details\.md/, 'the details survive the refinement');
    assert.match(buildPrompt(art, { stage: 'views', redo: true, note: 'x' }), /do not repeat the same idea/);
  }
});

test('a mine of Common gets orders of its own (T231)', async t => {
  const { call, pair, content, calls } = await setup(t);
  await pair();
  await createArt(content, { race: 'common', unit: 'gold-mine', name: 'Gold Mine', kind: 'building', unitId: 'brg0' });
  await createArt(content, { race: 'common', unit: 'dragon-temple', name: 'Dragon Temple', kind: 'building', unitId: 'btdr' });
  assert.equal((await call('/api/runs', { race: 'common', unit: 'gold-mine', stage: 'options' })).status, 201);
  const mine = promptOf((await calls('launch')).at(-1));
  assert.match(mine, /belongs to no race/);
  assert.match(mine, /never built/);
  assert.equal((await call('/api/runs', { race: 'common', unit: 'dragon-temple', stage: 'options' })).status, 201);
  const temple = promptOf((await calls('launch')).at(-1));
  assert.match(temple, /belongs to no race/);
  assert.doesNotMatch(temple, /never built/);
  await createArt(content, { race: 'common', unit: 'shrine', name: 'Shrine', kind: 'building', unitId: 'bmsh' });
  assert.equal((await call('/api/runs', { race: 'common', unit: 'shrine', stage: 'options' })).status, 201);
  const shrine = promptOf((await calls('launch')).at(-1)); // T234
  assert.match(shrine, /belongs to no race.*heroes receive quests/);
  assert.doesNotMatch(shrine, /It is a mine|colour of its owner/);
});

test('guardians and spider eggs get orders of their own, at every stage (T237)', () => {
  const guardian = { race: 'common', unit: 'stone-guardian', name: 'Stone Guardian', kind: 'building', unitId: 'bwgs' };
  const eggs = { race: 'dark-elves', unit: 'spider-eggs', name: 'Spider Eggs', kind: 'building', unitId: 'bmeg' };
  for (const stage of ['options', 'views', 'model', 'animation']) {
    const first = buildPrompt(guardian, { stage });
    assert.match(first, /belongs to no race.*colour of the player who summoned it.*guardian.*summoned.*without builders, scaffolding or crane/i);
    assert.doesNotMatch(first, /ruin|heroes receive quests|It is a mine/);
    const second = buildPrompt(eggs, { stage });
    assert.match(second, /Queen Spider.*without builders, scaffolding or crane/);
    assert.doesNotMatch(second, /belongs to no race|ruin/);
  }
  assert.doesNotMatch(buildPrompt({ ...eggs, unit: 'dark-spire', unitId: 'bke0' }, { stage: 'options' }), /Queen Spider/);
});

test('the Pyramid gets orders of its own (T253)', () => {
  const art = { race: 'common', unit: 'pyramid', name: 'Pyramid', kind: 'building', unitId: 'bzpy' };
  for (const stage of ['options', 'views', 'model', 'animation']) {
    const orders = buildPrompt(art, { stage });
    assert.match(orders, /belongs to no race.*no team colour.*12 by 11 cells.*stage 1 is the ruin.*without builders, scaffolding or crane/);
    assert.doesNotMatch(orders, /heroes receive quests|colour of its owner/);
  }
});

test('what magic summons gets orders of its own, at every stage (T238, T240)', () => {
  for (const [unitId, name, own] of [['bwic', 'Wall of Ice', /section of wall.* ice/], ['bwbr', 'Wall of Thorns', /bramble/],
    ['bmbp', 'Black Portal', /Undead/], ['bmcp', 'Circle of Power', /Summoning magic/]]) {
    const art = { race: 'common', unit: name.toLowerCase().replaceAll(' ', '-'), name, kind: 'building', unitId };
    for (const stage of ['options', 'views', 'model', 'animation']) {
      const orders = buildPrompt(art, { stage });
      assert.match(orders, /belongs to no race.*player who summoned it.*never built.*without builders, scaffolding or crane/);
      assert.match(orders, own);
      assert.doesNotMatch(orders, /ruin|guardian|It is a mine|undefined/);
    }
  }
});

test('one run per unit, a limit in total, and what each one says', async t => {
  const { call, pair, add, content, setState } = await setup(t, { HUB_MAX_RUNS: '2' });
  await pair();
  await createArt(content, { race: 'wood-elves', unit: 'druid', name: 'Druid' });
  await createArt(content, { race: 'wood-elves', unit: 'ent', name: 'Ent' });
  const run = (await call('/api/runs', { ...archer, stage: 'options' })).data;
  assert.match((await call('/api/runs', { ...archer, stage: 'options' })).data.error, /already working on Archer/);
  assert.equal((await call('/api/runs', { ...archer, unit: 'druid', stage: 'options' })).status, 201);
  assert.match((await call('/api/runs', { ...archer, unit: 'ent', stage: 'options' })).data.error, /2 runs are open/);
  assert.equal((await call('/api/runs/' + run.id)).data.messages[0], 'All of it');
  const { data } = await call('/api/runs');
  assert.deepEqual([data.paired, data.runs[1].name, data.runs[1].state, data.runs[1].message], [true, 'Archer', 'working', 'Working on it']);
  const stranger = await call('/api/runs', undefined, { cookie: '' });
  assert.deepEqual([stranger.data.paired, stranger.data.runs[1].message], [false, '']);
  await setState({ agents: [{ orcaSessionId: 'chat-1', state: 'waiting' }] });
  await add('concept/option-a');
  await new Promise(resolve => setTimeout(resolve, 3100));
  assert.equal((await call('/api/runs')).data.runs[1].state, 'needs-you');
});

test('ten runs may be open at the same time (T267)', async t => {
  const { call, pair, content } = await setup(t);
  await pair();
  assert.equal((await call('/api/runs')).data.limit, 10);
  for (let index = 1; index <= 10; index += 1) {
    await createArt(content, { race: 'wood-elves', unit: 'elf-' + index, name: 'Elf ' + index });
    assert.equal((await call('/api/runs', { race: 'wood-elves', unit: 'elf-' + index, stage: 'options' })).status, 201);
  }
  assert.match((await call('/api/runs', { ...archer, stage: 'options' })).data.error, /10 runs are open/);
});

test('a request about a voice says where the recipe and the tools are (T267)', () => {
  const orders = buildPrompt({ race: 'dwarves', unit: 'dwarf-lord', name: 'Dwarf Lord' }, { slot: 'voice/lines', version: 'v001', note: 'Rougher' });
  assert.match(orders, /art\/pipeline\/voice\/README\.md/);
  assert.match(orders, /content\/voice\/recipe\.json/);
});

test('a card asks for a new version, and nothing is written when Orca is closed', async t => {
  const { call, pair, add, calls, setState, art } = await setup(t);
  await pair();
  await add('concept/axe');
  const input = { ...archer, slot: 'concept/axe', version: 'v001', note: 'Longer handle """ now' };
  await setState({ agents: [], down: true });
  assert.equal((await call('/api/runs', input)).status, 503);
  assert.equal((await call('/api/runs')).data.runs.length, 0);
  assert.equal((await art()).slots['concept/axe'].requests.length, 1, 'the request itself stays');
  await setState({ agents: [] });
  assert.equal((await call('/api/runs', input)).status, 201);
  const prompt = promptOf((await calls('launch')).at(-1));
  assert.match(prompt, /new version of `concept\/axe`, starting from v001/);
  assert.equal(prompt.split('"""').length, 3);
});

test('with pairing off, the home network starts runs without a code', async t => {
  const { call, calls } = await setup(t, { HUB_PAIRING: 'off' });
  assert.equal((await call('/api/runs')).data.paired, true);
  assert.equal((await call('/api/runs', { ...archer, stage: 'options' }, { 'Content-Type': 'text/plain' })).status, 415, 'another site cannot send it');
  assert.equal((await call('/api/runs', { ...archer, stage: 'options' })).status, 201);
  assert.equal((await calls('launch')).length, 1);
});

test('every chat reserves its task number with the command, and deletes only its own scratch files (T545, T549)', () => {
  const unit = { race: 'dwarves', unit: 'dwarf-lord', name: 'Dwarf Lord' };
  const chats = { stage: buildPrompt(unit, { stage: 'options' }), version: buildPrompt(unit, { slot: 'model/light', version: 'v001', note: 'Slimmer' }),
    building: buildPrompt({ ...unit, kind: 'building' }, { stage: 'views' }), vfx: buildVfxPrompt(unit, { stage: 'concept', note: '' }),
    effect: buildEffectPrompt({ id: 'fire', name: 'Fire', state: 'made' }, 'Redder') };
  for (const [name, orders] of Object.entries(chats)) {
    assert.match(orders, /After the merge and the push, delete the scratch files this session made, and only those/, name);
    assert.ok(orders.indexOf('delete the scratch files') < orders.indexOf('Finish with a short summary'), name + ': before the summary');
    assert.match(orders, /"Scratch files" in agents\/README\.md/, name);
    assert.match(orders, /agents\/new-task\.sh claude <slug>/, name + ': the number comes from the command (T549)');
    assert.doesNotMatch(orders, /next free T number/, name);
  }
});

test('home network addresses', () => {
  for (const address of ['127.0.0.1', '::1', '192.168.68.76', '::ffff:192.168.68.76', '10.0.0.4', '172.16.3.1', 'fe80::1']) assert.equal(isHome(address), true, address);
  for (const address of ['8.8.8.8', '::ffff:8.8.8.8', '172.32.0.1', '2001:db8::1', undefined]) assert.equal(isHome(address), false, String(address));
});

test('one press takes the levels of a building along, and a level can go alone (T372)', async t => {
  const { call, pair, content, root, calls, finish } = await setup(t);
  await pair();
  const keep = { race: 'dwarves', unit: 'eyrie' };
  await createArt(content, { ...keep, name: 'Eyrie', kind: 'building', unitId: 'bae0' });
  const add = async (...keys) => {
    for (const key of keys) {
      await new Promise(resolve => setTimeout(resolve, 3));
      await addFile({ content, media: join(root, 'media') }, { ...keep, stage: key.split('/')[0], slot: key.split('/')[1],
        name: /^(model|animation)/.test(key) ? 'a.glb' : 'sheet.png', data: Buffer.from(key) });
    }
  };
  const flow = async () => (await call('/api/flow/dwarves/eyrie')).data;
  const approved = async key => (await readArt(content, keep)).slots[key].approved;
  const press = async input => {
    const answer = await call('/api/runs', { ...keep, ...input });
    assert.equal(answer.status, 201, answer.data.error);
    await finish();
    return { run: answer.data, prompt: promptOf((await calls('launch')).at(-1)) };
  };
  await add('concept/option-a', 'concept/option-b', 'concept/option-c');
  assert.deepEqual((await flow()).action.along.map(entry => entry.level), [2, 3]);
  assert.equal((await call('/api/runs', { ...keep, level: 2, stage: 'concept' })).status, 409, 'level 1 comes first');
  const first = await press({ stage: 'concept', option: 'concept/option-a', to: 3 });
  assert.match(first.prompt, /`concept\/level-3`/);
  assert.deepEqual(first.run.levels, [1, 2, 3]);
  assert.equal(first.run.name, 'Eyrie · levels 1, 2 and 3');

  await add('concept/character', 'concept/level-2', 'concept/level-3');
  const approve = { stage: 'views', version: 'v001', to: 3 };
  assert.equal((await call('/api/runs', { ...keep, ...approve, versions: { 2: 'v001', 3: 'v009' } })).status, 409, 'only what is on the screen');
  assert.equal(await approved('concept/character'), null, 'nothing is approved by a refused press');
  assert.equal((await call('/api/runs', { ...keep, ...approve, to: 4, versions: {} })).status, 409);
  await press({ ...approve, to: 2, versions: { 2: 'v001' } });
  assert.deepEqual([await approved('concept/character'), await approved('concept/level-2'), await approved('concept/level-3')], ['v001', 'v001', null]);

  await add('views/body', 'concept/stage-1', 'concept/stage-2', 'views/stage-1', 'views/stage-2', 'views/level-2');
  await press({ stage: 'model' });
  assert.deepEqual([await approved('views/body'), await approved('views/level-2')], ['v001', null], 'level 1 alone accepts only its own');
  await add('model/body', 'model/light', 'model/stage-1', 'model/stage-2');
  const second = await press({ level: 2, stage: 'model' });
  assert.equal(await approved('views/level-2'), 'v001');
  assert.equal(second.run.name, 'Eyrie · level 2');
  assert.match(second.prompt, /^Eyrie \(dwarves\), level 2: make the 3D model/);

  const redo = await press({ level: 3, stage: 'views', version: 'v001' });
  assert.match(redo.prompt, /`views\/level-3`/);
  const again = await press({ level: 2, stage: 'views', redo: true, note: 'Taller tower' });
  assert.match(again.prompt, /level 2: redo[\s\S]*Taller tower/);
  const slot = await press({ slot: 'concept/level-3', version: 'v001', note: 'More nests' });
  assert.match(slot.prompt, /level 3 of 3/);
  assert.equal((await call('/api/runs', { ...keep, level: 9, stage: 'concept' })).status, 404);
  assert.equal((await call('/api/runs', { ...archer, level: 2, stage: 'concept' })).status, 404);
  // Level 1 is approved in the game, then level 2; neither starts a chat (T371).
  const finishAt = input => call('/api/flow/dwarves/eyrie/finish', input);
  await add('animation/construction');
  await addFile({ content, media: join(root, 'media') }, { ...keep, stage: 'model', slot: 'assembled', name: 'in-game.png', data: Buffer.from('1') });
  await add('model/level-2', 'model/level-2-light', 'animation/level-2-upgrade');
  await addFile({ content, media: join(root, 'media') }, { ...keep, stage: 'model', slot: 'level-2-assembled', name: 'in-game.png', data: Buffer.from('2') });
  assert.match((await finishAt({ version: 'v001', level: 2 })).data.error, /Level 1 needs its approval in the game first/);
  assert.equal((await finishAt({ version: 'v001' })).status, 200);
  const launched = (await calls('launch')).length;
  assert.equal((await readArt(content, keep)).steps.game.by, 'owner');
  assert.equal(await approved('animation/level-2-upgrade'), null, 'level 2 is not approved with level 1');
  const ended = await finishAt({ version: 'v001', level: 2 });
  assert.equal(ended.status, 200, ended.data.error);
  assert.deepEqual([await approved('animation/level-2-upgrade'), await approved('model/level-2-assembled')], ['v001', 'v001']);
  assert.equal(ended.data.levels[1].action.type, 'end');
  assert.equal((await calls('launch')).length, launched);
  const listed = (await call('/api/flow')).data.find(entry => entry.unit === 'eyrie');
  assert.equal(listed.levels.length, 3);
});

const library = { effects: {
  breath: { name: 'Dragon breath', state: 'made', units: ['wood-elves/drake'], clips: [] },
  arrows: { name: 'Arrow trails', state: 'made', units: [], clips: [] },
  magic: { name: 'Spells', state: 'idea', units: [], clips: [] },
  blood: { name: 'Blood', state: 'made', clips: [] },
} };
async function vfxSetup(t) {
  const all = await setup(t);
  await mkdir(join(all.content, 'effects'));
  await writeFile(join(all.content, 'effects/library.json'), JSON.stringify(library));
  await all.pair();
  const later = async (...args) => { await new Promise(resolve => setTimeout(resolve, 5)); return all.add(...args); };
  return { ...all, add: later, vfx: async () => (await all.call('/api/flow/wood-elves/archer')).data.vfx,
    press: input => all.call('/api/runs', { ...archer, ...input }), last: async () => promptOf((await all.calls('launch')).at(-1)) };
}

test('a new effect goes from its concept to Unreal beside the other stages (T531)', async t => {
  const { add, vfx, press, last, finish, call, art, content } = await vfxSetup(t);
  assert.deepEqual(await vfx(), { stages: [{ id: 'concept', name: 'Concept', state: 'todo' }, { id: 'unreal', name: 'Unreal', state: 'todo' }],
    used: [], inGame: false, action: { type: 'start' } });

  // The concept goes beside a run of the unit, but only one of them.
  assert.equal((await press({ stage: 'options' })).status, 201);
  const made = await press({ vfx: 'concept', note: 'Green sparks' });
  assert.equal(made.status, 201, made.data.error);
  assert.deepEqual([made.data.track, made.data.stage], ['vfx', 'vfx-concept']);
  assert.match(await last(), /`vfx\/concept`[\s\S]*Green sparks/);
  assert.equal((await press({ vfx: 'concept' })).status, 409);
  await finish();

  await add('vfx/concept');
  let now = await vfx();
  assert.deepEqual([now.action.type, now.action.version, now.stages[0].state], ['approve', 'v001', 'now']);
  assert.match(now.action.wait, /not in Unreal/);
  assert.equal((await press({ vfx: 'unreal', version: 'v001' })).status, 409, 'nothing to put it on');
  await add('model/assembled', 'in-game.png');
  await approveVersion(content, { ...archer, stage: 'model', slot: 'assembled', version: 'v001' });
  assert.equal((await press({ vfx: 'unreal', version: 'v002' })).status, 409, 'only what is on the screen is approved');
  assert.equal((await press({ vfx: 'unreal', version: 'v001' })).status, 201);
  assert.equal((await art()).slots['vfx/concept'].approved, 'v001');
  assert.match(await last(), /`vfx\/attack`[\s\S]*`model\/assembled`/);
  assert.equal((await press({ stage: 'options' })).status, 409, 'the Unreal part goes alone');
  await finish();
  assert.equal((await vfx()).action.type, 'launch', 'nothing was made: press again');

  await add('vfx/attack', 'effect.mp4');
  await add('model/assembled', 'in-game.mp4');
  now = await vfx();
  assert.deepEqual(now.action, { type: 'finish', key: 'vfx/attack', version: 'v001', assembled: 'v002', label: 'Approve the effect' });
  const path = '/api/vfx/wood-elves/archer/finish';
  assert.equal((await call(path, { version: 'v001', assembled: 'v001' })).status, 409);
  const done = await call(path, { version: 'v001', assembled: 'v002' });
  assert.equal(done.status, 200, done.data.error);
  assert.deepEqual([done.data.vfx.action.type, done.data.vfx.stages.map(stage => stage.state)], ['end', ['done', 'done']]);
  assert.equal((await art()).slots['model/assembled'].approved, 'v002');

  await add('vfx/concept');
  assert.equal((await vfx()).action.type, 'approve', 'a newer concept opens it again');
});

test('an effect of the library is made again in a chat of its own (T536)', async t => {
  const { add, press, last, finish, call } = await vfxSetup(t);
  const redo = (redoEffect, note) => call('/api/runs', { redoEffect, note });
  for (const bad of ['none', 'constructor', 7]) assert.equal((await redo(bad, 'Hotter')).status, 404, String(bad));
  assert.equal((await redo('breath', ' ')).status, 400, 'a note says what is wrong');
  const run = await redo('breath', 'Looks like a cloud');
  assert.equal(run.status, 201, run.data.error);
  assert.deepEqual([run.data.track, run.data.effect, run.data.name], ['effect', 'breath', 'Effect: Dragon breath']);
  const prompt = await last();
  assert.match(prompt, /art\/pipeline\/vfx\.md/);
  assert.match(prompt, /`breath`[\s\S]*wood-elves\/drake[\s\S]*Looks like a cloud/);
  assert.equal((await redo('breath', 'Again')).status, 409, 'one chat for each effect');
  assert.equal((await redo('blood', 'Less')).status, 201, 'an effect of no unit too');
  assert.match(await last(), /Blood/);
  assert.equal((await redo('magic', 'Blue')).status, 201);
  assert.match(await last(), /make the effect "Spells"/, 'an idea is made for the first time');
  assert.equal((await press({ stage: 'options' })).status, 201, 'the units go on');

  // The Unreal part of the effects of a unit waits for the effect it would take.
  await finish();
  await redo('arrows', 'Thinner');
  await add('model/assembled', 'in-game.png');
  assert.equal((await press({ vfx: 'unreal', effect: 'arrows' })).status, 409);
  await finish();
  assert.equal((await press({ vfx: 'unreal', effect: 'arrows' })).status, 201);
  assert.equal((await redo('arrows', 'Thinner still')).status, 409, 'and the other way round');
});

test('a unit takes an effect that exists (T531)', async t => {
  const { add, vfx, press, last, finish, content } = await vfxSetup(t);
  const link = effect => press({ vfx: 'unreal', effect });
  assert.equal((await link('breath')).status, 409, 'not in Unreal yet');
  await add('model/assembled', 'in-match.png');
  for (const bad of ['magic', 'blood', 'none', 'constructor']) assert.equal((await link(bad)).status, 400, bad);
  assert.equal((await press({ vfx: 'other' })).status, 400);
  const run = await link('breath');
  assert.equal(run.status, 201, run.data.error);
  assert.match(await last(), /Dragon breath[\s\S]*`breath`[\s\S]*wood-elves\/drake/);
  await finish();
  await add('vfx/attack', 'effect.mp4');
  assert.deepEqual((await vfx()).action, { type: 'finish', key: 'vfx/attack', version: 'v001', assembled: null, label: 'Approve the effect' }, 'the flow of the unit approves its model');

  // A note on its card is about the effect too.
  assert.equal((await press({ slot: 'vfx/attack', version: 'v001', note: 'Wider' })).data.track, 'vfx');
  assert.match(await last(), /new version of vfx\/attack[\s\S]*Wider/);
  assert.equal((await vfx()).stages[1].state, 'now');

  await writeFile(join(content, 'effects/library.json'), JSON.stringify({ effects: { arrows: { ...library.effects.arrows, units: ['wood-elves/archer'] } } }));
  assert.deepEqual((await vfx()).used, [{ id: 'arrows', name: 'Arrow trails' }]);
  await writeFile(join(content, 'effects/library.json'), '{ nope');
  assert.deepEqual((await vfx()).used, [], 'a broken library does not stop the flow');
});

test('a screen of the game goes through options, design and Unreal, and takes more options at any time (T538)', async t => {
  const { call, pair, content, root, calls, finish } = await setup(t);
  await pair();
  await cp(join(hub, '../content/art/screen-standard.json'), join(content, 'art/screen-standard.json'));
  const hud = { race: 'ui', unit: 'match-hud' };
  assert.equal((await call('/api/art', { ...hud, name: 'Match HUD', kind: 'screen' })).status, 201);
  const add = (key, name = 'hero.png', extra = {}) => addFile({ content, media: join(root, 'media') }, { ...hud,
    stage: key.split('/')[0], slot: key.split('/')[1], name, data: Buffer.from(key + name), ...extra });
  const flow = async () => (await call('/api/flow/ui/match-hud')).data;
  const press = async input => {
    const answer = await call('/api/runs', { ...hud, ...input });
    assert.equal(answer.status, 201, answer.data.error);
    await finish();
    await new Promise(resolve => setTimeout(resolve, 5));
    const prompt = promptOf((await calls('launch')).at(-1));
    assert.match(prompt, /\(a screen of the game\)/);
    assert.match(prompt, /"Screens"/);
    assert.doesNotMatch(prompt, /T-pose|skeleton|gear|Tripo|WBC2 original/);
    return prompt;
  };
  const first = await flow();
  assert.deepEqual(first.stages.map(stage => stage.name), ['Options', 'Design', 'Unreal']);
  assert.equal(first.vfx, undefined);
  assert.equal(first.voice, undefined);
  assert.match(await press({ stage: 'options' }), /three/i);
  for (const letter of 'abc') await add('concept/option-' + letter);
  assert.equal((await flow()).action.type, 'pick');
  assert.equal((await call('/api/runs', { ...hud, more: true, note: ' ' })).status, 400);
  assert.match(await press({ more: true, note: 'Round minimap' }), /beside those[^]*Round minimap/);
  await add('concept/option-d');
  assert.match(await press({ stage: 'concept', option: 'concept/option-d' }), /concept\/option-d@v001/);
  await add('concept/character');
  assert.equal((await flow()).action.type, 'approve');

  // Another option can take its place later, and more can still be asked for.
  assert.equal((await call('/api/runs', { ...hud, stage: 'concept', option: 'concept/option-z' })).status, 400);
  assert.match(await press({ stage: 'concept', option: 'concept/option-a' }), /concept\/option-a@v001/);
  assert.equal((await readArt(content, hud)).slots['concept/character'].status, 'retake');
  await add('concept/character');
  await press({ more: true, note: 'One more' });
  assert.match(await press({ stage: 'game', version: 'v002' }), /by click and by its key/);
  await add('model/assembled', 'in-match.png');
  assert.equal((await flow()).action.type, 'finish');
  assert.equal((await call('/api/flow/ui/match-hud/finish', { version: 'v001' })).data.action.type, 'end');
  // Only screens take these.
  assert.equal((await call('/api/runs', { ...archer, more: true, note: 'x' })).status, 409);
});

test('each civilization has the backgrounds of its panels, with the flow of a screen and orders of its own (T551)', async t => {
  const { call, pair, content, root, calls, finish } = await setup(t);
  await pair();
  await cp(join(hub, '../content/art/screen-standard.json'), join(content, 'art/screen-standard.json'));
  const panels = { race: 'wood-elves', unit: 'hud-panels' };
  assert.equal((await call('/api/art', { ...panels, name: 'Panel backgrounds', kind: 'screen' })).status, 201);
  const add = key => addFile({ content, media: join(root, 'media') }, { ...panels,
    stage: key.split('/')[0], slot: key.split('/')[1], name: 'hero.png', data: Buffer.from(key) });
  const press = async input => {
    const answer = await call('/api/runs', { ...panels, ...input });
    assert.equal(answer.status, 201, answer.data.error);
    await finish();
    await new Promise(resolve => setTimeout(resolve, 5));
    const prompt = promptOf((await calls('launch')).at(-1));
    assert.match(prompt, /\(the panel backgrounds of a civilization\)/);
    assert.match(prompt, /"Panel backgrounds"/);
    assert.match(prompt, /style wood-elves/);
    assert.doesNotMatch(prompt, /three different layouts|content\/ui\/layout\.json/);
    return prompt;
  };
  assert.match(await press({ stage: 'options' }), /three/i);
  for (const letter of 'abc') await add('concept/option-' + letter);
  assert.match(await press({ stage: 'concept', option: 'concept/option-b' }), /darker than the words/);
  await add('concept/character');
  assert.match(await press({ more: true, note: 'More roots' }), /beside those[^]*More roots/);
  assert.match(await press({ stage: 'game', version: 'v001' }), /civilization of the player/);
});
