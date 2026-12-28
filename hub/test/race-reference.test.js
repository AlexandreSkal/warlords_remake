import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdir, mkdtemp, readdir, readFile, rm, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
import { howToWork } from '../server/art-flow.js';
import { addImage, approvePrompt, imageFile, loadReferenceBoard, saveText, validateReference } from '../server/race-reference.js';

const png = Buffer.from('89504e470d0a1a0a0000', 'hex');
const board = { format: 'warlords-race-reference', version: 1, race: 'barbarians', background: 'Riders of the plains.', prompt: 'Tall, blue war paint.',
  images: [{ id: 'chief', group: 'WBC2', name: 'Chief', file: 'extracted/faces/chief.png', take: 'The paint' }],
  links: [{ name: 'A book', url: 'https://example.com/book', take: 'The cloaks' }],
  proofs: [] };

async function setup(t, source = board) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-reference-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const roots = { content: join(root, 'content'), media: join(root, 'media'), reference: join(root, 'extracted') };
  await mkdir(join(roots.content, 'art/barbarians'), { recursive: true });
  await mkdir(join(roots.reference, 'faces'), { recursive: true });
  await writeFile(join(roots.reference, 'faces/chief.png'), png);
  if (source) await writeFile(join(roots.content, 'art/barbarians/reference.json'), JSON.stringify(source));
  return { root, roots };
}

test('every committed board is valid', async () => {
  const art = new URL('../../content/art/', import.meta.url);
  let found = 0;
  for (const race of await readdir(art)) {
    const text = await readFile(new URL(race + '/reference.json', art), 'utf8').catch(() => null);
    if (!text) continue;
    found++;
    assert.deepEqual(validateReference(JSON.parse(text), race), [], race);
  }
  assert.ok(found >= 12);
});

test('a wrong board says what is wrong', () => {
  const wrong = change => validateReference({ ...board, ...change }, 'barbarians').join();
  assert.equal(wrong({}), '');
  assert.match(wrong({ race: 'orcs' }), /race/);
  assert.match(wrong({ images: [board.images[0], board.images[0]] }), /images/);
  for (const file of ['../secret.png', 'extracted/../../x.png', '/etc/x.png', 'content/x.png', 'extracted/x.json']) {
    assert.match(wrong({ images: [{ ...board.images[0], file }] }), /images/, file);
  }
  assert.match(wrong({ links: [{ ...board.links[0], url: 'javascript:alert(1)' }] }), /links/);
});

test('the owner approves a prompt, and any change of it asks again', async t => {
  const { roots } = await setup(t);
  let state = await loadReferenceBoard(roots, 'barbarians');
  assert.equal(state.approved, false);
  state = await approvePrompt(roots, 'barbarians', { hash: state.hash });
  assert.equal(state.approved, true);
  state = await saveText(roots, 'barbarians', { background: 'Riders of the high plains.', prompt: board.prompt, hash: state.hash });
  assert.equal(state.approved, true, 'the background is not the prompt');
  state = await saveText(roots, 'barbarians', { background: 'Riders.', prompt: 'Tall, red war paint.', hash: state.hash });
  assert.equal(state.approved, false);
  assert.equal(state.board.images.length, 1);
});

test('a save or an approval of an older text is refused', async t => {
  const { roots } = await setup(t);
  const { hash } = await loadReferenceBoard(roots, 'barbarians');
  await saveText(roots, 'barbarians', { background: 'New.', prompt: 'New.', hash });
  await assert.rejects(saveText(roots, 'barbarians', { background: 'Old.', prompt: 'Old.', hash }), { status: 409 });
  await assert.rejects(approvePrompt(roots, 'barbarians', { hash }), { status: 409 });
});

test('an empty prompt cannot be approved, and a race starts without a board', async t => {
  const { roots } = await setup(t, null);
  let state = await loadReferenceBoard(roots, 'barbarians');
  assert.equal(state.hash, null);
  assert.deepEqual(state.board.images, []);
  state = await saveText(roots, 'barbarians', { background: 'Riders.', prompt: '', hash: null });
  await assert.rejects(approvePrompt(roots, 'barbarians', { hash: state.hash }), { status: 400 });
  await assert.rejects(loadReferenceBoard(roots, '..'), { status: 400 });
});

test('proofs made with another prompt are marked', async t => {
  const { roots } = await setup(t);
  const first = await loadReferenceBoard(roots, 'barbarians');
  const proof = { id: 'man', name: 'Man', file: 'extracted/faces/chief.png', prompt: first.promptHash };
  await writeFile(join(roots.content, 'art/barbarians/reference.json'), JSON.stringify({ ...board, proofs: [proof] }));
  let state = await loadReferenceBoard(roots, 'barbarians');
  assert.equal(state.board.proofs[0].old, false);
  state = await saveText(roots, 'barbarians', { background: '', prompt: 'Other.', hash: state.hash });
  assert.equal(state.board.proofs[0].old, true);
  assert.equal('old' in JSON.parse(await readFile(join(roots.content, 'art/barbarians/reference.json'), 'utf8')).proofs[0], false);
});

test('a picture of the owner joins the board', async t => {
  const { roots } = await setup(t);
  const send = (data, more = {}) => addImage(roots, 'barbarians', { name: 'Axe thrower', group: 'Another game', take: 'The braid', data, ...more });
  const state = await send(png);
  const added = state.board.images.at(-1);
  assert.equal(added.group, 'Another game');
  assert.match(added.file, /^media\/references\/barbarians\/axe-thrower-[0-9a-f]{8}\.png$/);
  assert.deepEqual(await readFile(await imageFile(roots, 'barbarians', added.id)), png);
  await assert.rejects(send(png), { status: 409 });
  await assert.rejects(send(Buffer.from('<svg onload=alert(1)>')), { status: 415 });
  await assert.rejects(send(png, { name: ' ' }), { status: 400 });
});

test('only pictures of the board are served, and never through a link', async t => {
  const { root, roots } = await setup(t);
  assert.match(await imageFile(roots, 'barbarians', 'chief'), /chief\.png$/);
  assert.equal(await imageFile(roots, 'barbarians', 'other'), null);
  await writeFile(join(root, 'secret.png'), png);
  await rm(join(roots.reference, 'faces/chief.png'));
  assert.equal(await imageFile(roots, 'barbarians', 'chief'), null);
  await symlink(join(root, 'secret.png'), join(roots.reference, 'faces/chief.png'));
  assert.equal(await imageFile(roots, 'barbarians', 'chief'), null);
});

test('the CLI gives the prompt only when the owner approved it', async t => {
  const { roots } = await setup(t);
  const cli = fileURLToPath(new URL('../server/art-cli.js', import.meta.url));
  const run = (...args) => promisify(execFile)(process.execPath, [cli, 'prompt', 'barbarians', ...args], { env: { ...process.env, HUB_CONTENT_DIR: roots.content } });
  await assert.rejects(run(), /not approved/);
  assert.equal((await run('--draft')).stdout, board.prompt + '\n');
  await approvePrompt(roots, 'barbarians', { hash: (await loadReferenceBoard(roots, 'barbarians')).hash });
  assert.equal((await run()).stdout, board.prompt + '\n');
});

test('the runs of the Hub start from the base prompt of the race', () => {
  const run = kind => howToWork({ race: 'barbarians', unit: 'rider', name: 'Rider', ...(kind ? { kind } : {}), slots: {} }).join('\n');
  assert.match(run(), /art-cli\.js prompt barbarians/);
  assert.doesNotMatch(run('building'), /art-cli\.js prompt/);
});
