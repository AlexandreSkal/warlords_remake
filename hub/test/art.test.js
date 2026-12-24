import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, stat, symlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { once } from 'node:events';
import { Readable, Writable } from 'node:stream';
import test from 'node:test';
import {
  addFile, approveVersion, artRoute, createArt, deleteArt, fileKind, findArt, linkVersion, listArt, readArt, requestVersion, validateArt,
} from '../server/art.js';
import { readdir } from 'node:fs/promises';

async function roots(t) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-art-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const content = join(directory, 'content');
  const media = join(directory, 'media');
  await mkdir(content);
  return { content, media, directory };
}

const png = Buffer.from('89504e470d0a1a0a0000000d49484452', 'hex');
const unit = { race: 'dwarves', unit: 'dwarf-infantry' };

test('creating art writes a manifest with fixed stages and no slots', async t => {
  const { content } = await roots(t);
  const art = await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  assert.equal(art.format, 'warlords-art');
  assert.equal(art.name, 'Dwarf Infantry');
  assert.deepEqual(art.slots, {});
  const saved = JSON.parse(await readFile(join(content, 'art/dwarves/dwarf-infantry/art.json'), 'utf8'));
  assert.deepEqual(saved, art);
  await assert.rejects(createArt(content, { ...unit, name: 'Again' }), { status: 409 });
});

test('the first file of a slot becomes v001 in review; images stay in content', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const art = await addFile({ content, media }, {
    ...unit, stage: 'concept', slot: 'body', name: 'body-tpose-front.png', data: png,
    author: 'claude', note: 'T-pose base body', tool: { provider: 'canva' }, verdict: { result: 'pass', reason: 'front' },
  });
  const slot = art.slots['concept/body'];
  assert.equal(slot.status, 'review');
  assert.equal(slot.approved, null);
  assert.equal(slot.versions.length, 1);
  const [version] = slot.versions;
  assert.equal(version.id, 'v001');
  assert.equal(version.author, 'claude');
  assert.deepEqual(version.verdict, { result: 'pass', reason: 'front' });
  assert.deepEqual(version.files.map(({ name, kind, store, size }) => ({ name, kind, store, size })),
    [{ name: 'body-tpose-front.png', kind: 'image', store: 'content', size: png.length }]);
  assert.match(version.files[0].sha256, /^[0-9a-f]{64}$/);
  assert.deepEqual(await readFile(join(content, 'art/dwarves/dwarf-infantry/concept/body/v001/body-tpose-front.png')), png);
});

test('videos and models are stored in the media root, outside content', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const art = await addFile({ content, media }, { ...unit, stage: 'animation', slot: 'walk', name: 'walk.mp4', data: Buffer.from('video') });
  assert.equal(art.slots['animation/walk'].versions[0].files[0].store, 'media');
  assert.equal(art.slots['animation/walk'].versions[0].files[0].kind, 'video');
  assert.equal((await stat(join(media, 'art/dwarves/dwarf-infantry/animation/walk/v001/walk.mp4'))).size, 5);
  await assert.rejects(stat(join(content, 'art/dwarves/dwarf-infantry/animation')), { code: 'ENOENT' });
});

test('voice lines are audio in the media root, served with their type (T267)', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const art = await addFile({ content, media }, { ...unit, stage: 'voice', slot: 'select-1', name: 'select-1.wav', data: Buffer.from('sound') });
  const [file] = art.slots['voice/select-1'].versions[0].files;
  assert.equal(file.kind, 'audio');
  assert.equal(file.store, 'media');
  assert.equal(fileKind('select-1.mp3'), 'audio');
  assert.equal((await stat(join(media, 'art/dwarves/dwarf-infantry/voice/select-1/v001/select-1.wav'))).size, 5);
});

test('a new version never overwrites and closes the open requests', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const add = extra => addFile({ content, media }, { ...unit, stage: 'concept', slot: 'shield', name: 'shield.png', data: png, ...extra });
  await add();
  let art = await approveVersion(content, { ...unit, stage: 'concept', slot: 'shield', version: 'v001' });
  assert.equal(art.slots['concept/shield'].approved, 'v001');
  assert.equal(art.slots['concept/shield'].status, 'approved');
  art = await requestVersion(content, { ...unit, stage: 'concept', slot: 'shield', note: 'Add the back view', from: 'v001' });
  assert.equal(art.slots['concept/shield'].status, 'retake');
  assert.equal(art.slots['concept/shield'].requests[0].note, 'Add the back view');
  assert.equal(art.slots['concept/shield'].requests[0].closedBy, null);
  art = await add({ basedOn: 'v001', note: 'Back view added' });
  const slot = art.slots['concept/shield'];
  assert.deepEqual(slot.versions.map(version => version.id), ['v001', 'v002']);
  assert.equal(slot.versions[1].basedOn, 'v001');
  assert.equal(slot.approved, 'v001', 'approval stays on v001 until the owner approves v002');
  assert.equal(slot.status, 'review');
  assert.equal(slot.requests[0].closedBy, 'v002');
  assert.ok(await stat(join(content, 'art/dwarves/dwarf-infantry/concept/shield/v001/shield.png')));
  assert.ok(await stat(join(content, 'art/dwarves/dwarf-infantry/concept/shield/v002/shield.png')));
});

test('files can be added to the latest unapproved version but never replace one', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const add = extra => addFile({ content, media }, { ...unit, stage: 'rig', slot: 'body', data: png, ...extra });
  await add({ name: 'preview.png' });
  const art = await add({ name: 'rig.fbx', version: 'v001' });
  assert.deepEqual(art.slots['rig/body'].versions[0].files.map(file => [file.name, file.kind, file.store]),
    [['preview.png', 'image', 'content'], ['rig.fbx', 'file', 'media']]);
  await assert.rejects(add({ name: 'preview.png', version: 'v001' }), { status: 409 });
  await approveVersion(content, { ...unit, stage: 'rig', slot: 'body', version: 'v001' });
  await assert.rejects(add({ name: 'extra.png', version: 'v001' }), { status: 409 });
  await assert.rejects(add({ name: 'extra.png', version: 'v009' }), { status: 404 });
});

test('approving moves only the pointer, can go back, and refuses hard failures', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const add = verdict => addFile({ content, media }, { ...unit, stage: 'concept', slot: 'helmet', name: 'helmet.png', data: png, verdict });
  await add();
  await add();
  await add({ result: 'hard_fail', reason: 'three-quarter view' });
  const approve = version => approveVersion(content, { ...unit, stage: 'concept', slot: 'helmet', version });
  assert.equal((await approve('v002')).slots['concept/helmet'].approved, 'v002');
  assert.equal((await approve('v001')).slots['concept/helmet'].approved, 'v001');
  await assert.rejects(approve('v003'), { status: 409 });
  await assert.rejects(approve('v004'), { status: 404 });
  const art = await readArt(content, unit);
  assert.equal(art.slots['concept/helmet'].versions.length, 3);
});

test('invalid names, stages, extensions and verdicts are refused', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const add = extra => addFile({ content, media }, { ...unit, stage: 'concept', slot: 'body', name: 'a.png', data: png, ...extra });
  for (const bad of [{ race: '..' }, { unit: 'A b' }, { stage: 'sketch' }, { slot: '../x' },
    { name: '../a.png' }, { name: 'a.exe' }, { name: '.png' }, { verdict: { result: 'maybe' } }]) {
    await assert.rejects(add(bad), { status: 400 }, JSON.stringify(bad));
  }
  await assert.rejects(addFile({ content, media }, { race: 'dwarves', unit: 'missing', stage: 'concept', slot: 'body', name: 'a.png', data: png }), { status: 404 });
  await assert.rejects(createArt(content, { race: 'dwarves', unit: 'x', name: '' }), { status: 400 });
});

test('a symlinked art directory is refused', async t => {
  const { content, media, directory } = await roots(t);
  await mkdir(join(directory, 'outside'));
  await mkdir(join(content, 'art/dwarves'), { recursive: true });
  await symlink(join(directory, 'outside'), join(content, 'art/dwarves/dwarf-infantry'));
  await assert.rejects(createArt(content, { ...unit, name: 'X' }), { status: 400 });
  await assert.rejects(addFile({ content, media }, { ...unit, stage: 'concept', slot: 'body', name: 'a.png', data: png }), { status: 400 });
});

test('the overview lists every unit with stage progress and open requests', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  await createArt(content, { race: 'undead', unit: 'skeleton', name: 'Skeleton' });
  await addFile({ content, media }, { ...unit, stage: 'concept', slot: 'body', name: 'a.png', data: png });
  await addFile({ content, media }, { ...unit, stage: 'concept', slot: 'axe', name: 'a.png', data: png });
  await approveVersion(content, { ...unit, stage: 'concept', slot: 'body', version: 'v001' });
  await requestVersion(content, { ...unit, stage: 'concept', slot: 'axe', note: 'Thicker blade', from: 'v001' });
  const list = await listArt(content);
  assert.deepEqual(list.map(entry => entry.unit), ['dwarf-infantry', 'skeleton']);
  assert.deepEqual(list[0].stages.concept, { slots: 2, approved: 1 });
  assert.deepEqual(list[0].stages.model, { slots: 0, approved: 0 });
  assert.equal(list[0].openRequests, 1);
  assert.equal(list[0].cover, '/art-media/dwarves/dwarf-infantry/concept/body/v001/a.png');
  // An approved option is the concept, so it leads over the T-pose (T150).
  await addFile({ content, media }, { ...unit, stage: 'concept', slot: 'option-f', name: 'sheet.png', data: png });
  await approveVersion(content, { ...unit, stage: 'concept', slot: 'option-f', version: 'v001' });
  assert.equal((await listArt(content))[0].cover, '/art-media/dwarves/dwarf-infantry/concept/option-f/v001/sheet.png');
});

test('the validator reports broken manifests written by hand', () => {
  assert.deepEqual(validateArt({ format: 'warlords-art', version: 1, race: 'dwarves', unit: 'x', name: 'X', slots: {} }), []);
  const errors = validateArt({ format: 'warlords-art', version: 1, race: 'dwarves', unit: 'x', name: 'X', slots: {
    'sketch/body': { approved: null, status: 'wip', requests: [], versions: [] },
    'concept/body': { approved: 'v002', status: 'done', requests: [], versions: [{ id: 'v001', files: [] }] },
  } });
  assert.ok(errors.some(error => error.includes('sketch/body')));
  assert.ok(errors.some(error => error.includes('approved')));
  assert.ok(errors.some(error => error.includes('status')));
});

async function callRoute(roots, method, path, { query = '', input, data, headers = {} } = {}) {
  let result;
  const request = Readable.from(data ? [data] : []);
  Object.assign(request, { method, headers: { 'content-type': 'application/octet-stream', ...headers } });
  const chunks = [];
  const response = Object.assign(new Writable({
    write(chunk, _, done) { chunks.push(chunk); done(); },
    final(done) { result = { status: this.statusCode, headers: this.headers, body: Buffer.concat(chunks) }; done(); },
  }), {
    headers: {}, statusCode: 200,
    writeHead(status, headers) { this.statusCode = status; Object.assign(this.headers, headers); },
  });
  const handled = await artRoute(request, response, path, new URLSearchParams(query), {
    ...roots, maxUpload: 64,
    body: async () => input,
    json: (_, status, value) => { result = { status, data: value }; },
  });
  if (response.writableEnded && !response.writableFinished) await once(response, 'finish');
  return handled ? result : null;
}

test('the routes create, upload, approve, request and serve with ranges', async t => {
  const { content, media } = await roots(t);
  const call = (...args) => callRoute({ content, media }, ...args);
  assert.equal(await call('GET', '/api/other'), null);
  assert.equal((await call('POST', '/api/art', { input: { ...unit, name: 'Dwarf Infantry' } })).status, 201);
  assert.equal((await call('GET', '/api/art/dwarves/dwarf-infantry')).data.name, 'Dwarf Infantry');
  assert.equal((await call('GET', '/api/art/dwarves/nobody')).status, 404);
  const upload = await call('POST', '/api/art/dwarves/dwarf-infantry/animation/walk/files',
    { query: 'name=walk.mp4&note=First%20walk&author=owner', data: Buffer.from('0123456789') });
  assert.equal(upload.status, 201);
  assert.equal(upload.data.slots['animation/walk'].versions[0].note, 'First walk');
  assert.equal((await call('POST', '/api/art/dwarves/dwarf-infantry/animation/walk/files',
    { query: 'name=big.mp4', data: Buffer.alloc(65) })).status, 413);
  const media200 = await call('GET', '/art-media/dwarves/dwarf-infantry/animation/walk/v001/walk.mp4');
  assert.equal(media200.status, 200);
  assert.equal(media200.headers['Content-Type'], 'video/mp4');
  assert.equal(media200.body.toString(), '0123456789');
  const partial = await call('GET', '/art-media/dwarves/dwarf-infantry/animation/walk/v001/walk.mp4', { headers: { range: 'bytes=2-5' } });
  assert.equal(partial.status, 206);
  assert.equal(partial.headers['Content-Range'], 'bytes 2-5/10');
  assert.equal(partial.body.toString(), '2345');
  assert.equal((await call('GET', '/art-media/dwarves/dwarf-infantry/animation/walk/v001/../../x.mp4')).status, 404);
  assert.equal((await call('GET', '/art-media/dwarves/dwarf-infantry/animation/walk/v001/missing.mp4')).status, 404);
  assert.equal((await call('POST', '/api/art/dwarves/dwarf-infantry/animation/walk/approve', { input: { version: 'v001' } })).data.slots['animation/walk'].approved, 'v001');
  const requested = await call('POST', '/api/art/dwarves/dwarf-infantry/animation/walk/request', { input: { note: 'Shorter steps', from: 'v001' } });
  assert.equal(requested.data.slots['animation/walk'].status, 'retake');
  assert.equal((await call('POST', '/api/art/dwarves/dwarf-infantry/animation/walk/request', { input: { note: '' } })).status, 400);
  assert.equal((await call('GET', '/api/art')).data[0].openRequests, 1);
});

test('downloads of non-media files are attachments', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  await addFile({ content, media }, { ...unit, stage: 'rig', slot: 'body', name: 'rig.fbx', data: Buffer.from('fbx') });
  const result = await callRoute({ content, media }, 'GET', '/art-media/dwarves/dwarf-infantry/rig/body/v001/rig.fbx');
  assert.equal(result.status, 200);
  assert.equal(result.headers['Content-Type'], 'application/octet-stream');
  assert.equal(result.headers['Content-Disposition'], 'attachment; filename="rig.fbx"');
});

test('concurrent uploads to one slot get distinct versions', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const arts = await Promise.all([1, 2, 3].map(() =>
    addFile({ content, media }, { ...unit, stage: 'concept', slot: 'body', name: 'a.png', data: png })));
  assert.equal(arts.at(-1).slots['concept/body'].versions.length, 3);
  const saved = await readArt(content, unit);
  assert.deepEqual(saved.slots['concept/body'].versions.map(version => version.id), ['v001', 'v002', 'v003']);
  await writeFile(join(content, 'art/dwarves/dwarf-infantry/art.json'), '{"format":"other"}');
  await assert.rejects(readArt(content, unit), { status: 500 });
});

test('unit pages find art by id, by linked unit id or by the same name in the race', async t => {
  const { content } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  await createArt(content, { race: 'undead', unit: 'skeleton-archer', name: 'Bone Archer', unitId: 'aubx' });
  assert.equal((await findArt(content, { race: 'dwarves', unit: 'dwarf-infantry' })).unit, 'dwarf-infantry');
  assert.equal((await findArt(content, { race: 'dwarves', unit: 'adix', name: '  dwarf  INFANTRY ' })).unit, 'dwarf-infantry');
  assert.equal((await findArt(content, { race: 'undead', unit: 'aubx', name: 'Other name' })).unit, 'skeleton-archer');
  assert.equal(await findArt(content, { race: 'humans', unit: 'adix', name: 'Dwarf Infantry' }), null);
  assert.equal(await findArt(content, { race: 'dwarves', unit: 'adhx', name: 'Dwarf Hero' }), null);
});

test('creating art for a name or unit id that already has art in the race is refused', async t => {
  const { content } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry', unitId: 'adix' });
  await assert.rejects(createArt(content, { race: 'dwarves', unit: 'adix', name: 'Dwarf infantry' }),
    error => error.status === 409 && /dwarves\/dwarf-infantry/.test(error.message) && error.existing.unit === 'dwarf-infantry');
  await assert.rejects(createArt(content, { race: 'dwarves', unit: 'other', name: 'Other', unitId: 'adix' }), { status: 409 });
  await assert.rejects(createArt(content, { race: 'dwarves', unit: 'x', name: 'X', unitId: 'Bad Id' }), { status: 400 });
  assert.equal((await createArt(content, { race: 'humans', unit: 'adix', name: 'Dwarf Infantry' })).race, 'humans');
});

test('deleting moves files to the trash: a version, a slot, then the whole unit', async t => {
  const { content, media } = await roots(t);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  const add = (slot, name) => addFile({ content, media }, { ...unit, stage: 'model', slot, name, data: png });
  await add('body', 'a.png');
  await addFile({ content, media }, { ...unit, stage: 'model', slot: 'body', name: 'a.glb', data: png, version: 'v001' });
  await add('body', 'b.png');
  await approveVersion(content, { ...unit, stage: 'model', slot: 'body', version: 'v002' });
  await add('shield', 's.png');

  let art = await deleteArt({ content, media }, { ...unit, stage: 'model', slot: 'body', version: 'v001' });
  assert.deepEqual(art.slots['model/body'].versions.map(version => version.id), ['v002']);
  assert.equal(art.slots['model/body'].approved, 'v002');
  await assert.rejects(stat(join(content, 'art/dwarves/dwarf-infantry/model/body/v001')), { code: 'ENOENT' });
  await assert.rejects(stat(join(media, 'art/dwarves/dwarf-infantry/model/body/v001')), { code: 'ENOENT' });
  const trash = join(media, '.trash');
  assert.equal((await readdir(trash)).length, 1);

  art = await deleteArt({ content, media }, { ...unit, stage: 'model', slot: 'body', version: 'v002' });
  assert.equal(art.slots['model/body'], undefined, 'the last version takes the slot with it');
  art = await deleteArt({ content, media }, { ...unit, stage: 'model', slot: 'shield' });
  assert.deepEqual(art.slots, {});
  await assert.rejects(deleteArt({ content, media }, { ...unit, stage: 'model', slot: 'shield' }), { status: 404 });
  await assert.rejects(deleteArt({ content, media }, { ...unit, stage: 'model', slot: 'x', version: 'v009' }), { status: 404 });

  assert.equal(await deleteArt({ content, media }, unit), null);
  assert.equal(await readArt(content, unit), null);
  assert.deepEqual(await listArt(content), []);
  assert.ok((await readdir(trash)).length >= 4, 'every deletion keeps a copy in the trash');
  await assert.rejects(deleteArt({ content, media }, unit), { status: 404 });
});

test('the routes find linked art and delete', async t => {
  const { content, media } = await roots(t);
  const call = (...args) => callRoute({ content, media }, ...args);
  await createArt(content, { ...unit, name: 'Dwarf Infantry' });
  assert.equal((await call('GET', '/api/art/dwarves/adix', { query: 'name=Dwarf%20Infantry' })).data.unit, 'dwarf-infantry');
  assert.equal((await call('GET', '/api/art/dwarves/adix')).status, 404);
  const duplicate = await call('POST', '/api/art', { input: { race: 'dwarves', unit: 'adix', name: 'Dwarf Infantry' } });
  assert.equal(duplicate.status, 409);
  assert.deepEqual(duplicate.data.existing, { race: 'dwarves', unit: 'dwarf-infantry' });
  await addFile({ content, media }, { ...unit, stage: 'concept', slot: 'body', name: 'a.png', data: png });
  assert.equal((await call('DELETE', '/api/art/dwarves/dwarf-infantry/concept/body/v001')).status, 200);
  assert.equal((await call('DELETE', '/api/art/dwarves/dwarf-infantry/concept/body')).status, 404);
  assert.equal((await call('DELETE', '/api/art/dwarves/dwarf-infantry')).status, 200);
  assert.equal((await call('GET', '/api/art/dwarves/dwarf-infantry')).status, 404);
});

test('a version records what it was made from in other slots', async t => {
  const store = await roots(t);
  await createArt(store.content, { ...unit, name: 'Dwarf Infantry' });
  const add = (stage, slot, more = {}) => addFile(store, { ...unit, stage, slot, name: 'a.png', data: png, ...more });
  await add('concept', 'axe');
  let art = await add('model', 'axe', { sources: ['concept/axe@v001'] });
  assert.deepEqual(art.slots['model/axe'].versions[0].sources, ['concept/axe@v001']);
  assert.equal('sources' in art.slots['concept/axe'].versions[0], false);
  await assert.rejects(add('model', 'axe', { sources: ['concept/axe@v009'] }), { status: 400 });
  await assert.rejects(add('model', 'axe', { sources: ['concept/axe'] }), { status: 400 });
  art = await readArt(store.content, unit);
  assert.equal(art.slots['model/axe'].versions.length, 1);

  await add('views', 'axe');
  art = await linkVersion(store.content, { ...unit, stage: 'views', slot: 'axe', version: 'v001', sources: ['model/axe@v001', 'model/axe@v001'] });
  assert.deepEqual(art.slots['views/axe'].versions[0].sources, ['model/axe@v001']);
  // No loops, not even through basedOn.
  const link = (stage, slot, version, sources) => linkVersion(store.content, { ...unit, stage, slot, version, sources });
  await assert.rejects(link('concept', 'axe', 'v001', ['views/axe@v001']), { status: 409 });
  await assert.rejects(link('concept', 'axe', 'v001', ['concept/axe@v001']), { status: 409 });
  await assert.rejects(link('concept', 'axe', 'v007', []), { status: 404 });
  await add('concept', 'axe', { basedOn: 'v001' });
  await assert.rejects(link('concept', 'axe', 'v001', ['concept/axe@v002']), { status: 409 });
  // An empty list clears the record.
  art = await link('views', 'axe', 'v001', []);
  assert.equal('sources' in art.slots['views/axe'].versions[0], false);
});

test('deleting a version hands its origins to what was made from it', async t => {
  const store = await roots(t);
  await createArt(store.content, { ...unit, name: 'Dwarf Infantry' });
  const add = (stage, slot, more = {}) => addFile(store, { ...unit, stage, slot, name: 'a.png', data: png, ...more });
  await add('concept', 'body');
  await add('views', 'body', { sources: ['concept/body@v001'] });
  await add('model', 'body', { sources: ['views/body@v001'] });
  await add('model', 'body', { basedOn: 'v001' });
  await add('model', 'body', { basedOn: 'v002' });
  await add('rig', 'body', { sources: ['model/body@v002'] });
  let art = await deleteArt(store, { ...unit, stage: 'views', slot: 'body' });
  assert.deepEqual(art.slots['model/body'].versions[0].sources, ['concept/body@v001']);
  art = await deleteArt(store, { ...unit, stage: 'model', slot: 'body', version: 'v002' });
  assert.equal(art.slots['model/body'].versions[1].basedOn, 'v001');
  assert.deepEqual(art.slots['rig/body'].versions[0].sources, ['model/body@v001']);
  art = await deleteArt(store, { ...unit, stage: 'model', slot: 'body', version: 'v001' });
  assert.equal(art.slots['model/body'].versions[0].basedOn, null);
  assert.deepEqual(art.slots['model/body'].versions[0].sources, ['concept/body@v001']);
  assert.deepEqual(art.slots['rig/body'].versions[0].sources, ['concept/body@v001']);
});

test('the validator refuses malformed sources', () => {
  const version = { id: 'v001', files: [], sources: ['concept/body'] };
  const art = { format: 'warlords-art', version: 1, race: 'dwarves', unit: 'x', name: 'X',
    slots: { 'model/body': { approved: null, status: 'review', requests: [], versions: [version] } } };
  assert.match(validateArt(art).join(), /model\/body v001: invalid sources/);
  version.sources = ['concept/body@v001'];
  assert.deepEqual(validateArt(art), []);
});
