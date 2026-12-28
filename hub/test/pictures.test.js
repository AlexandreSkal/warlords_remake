import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { Readable } from 'node:stream';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import { addFile, approveVersion, createArt, readArt, requestVersion } from '../server/art.js';
import { createPictures } from '../server/pictures.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const lord = { race: 'dwarves', unit: 'adgx' };
const hall = { race: 'dwarves', unit: 'hall' };

async function setup(t, blender = join(hub, 'e2e/fake-blender.cjs')) {
  const root = await mkdtemp(join(tmpdir(), 'hub-pictures-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const [content, media, reference] = ['content', 'media', 'reference'].map(name => join(root, name));
  await mkdir(reference, { recursive: true });
  await mkdir(join(content, 'ui/pictures'), { recursive: true });
  await writeFile(join(content, 'ui/pictures/pictures.json'), JSON.stringify({ size: 256, pictures: { citadel: { art: 'dwarves/hall', turn: 315, up: 35 } } }));
  await writeFile(join(reference, 'units-merged.json'), JSON.stringify([{ name: 'Dwarf Lord', code: 'ADGX', icon: 'icons/units/ADGX.png', races: ['Dwarves'] }]));
  await writeFile(join(reference, 'tech-tree.json'), JSON.stringify([{ race: 'Dwarves', buildings: [] }]));
  await mkdir(join(content, 'balance/units'), { recursive: true });
  await writeFile(join(content, 'balance/units/dwarf-lord.json'), JSON.stringify({ id: 'dwarf-lord', reference: 'ADGX' }));
  await createArt(content, { ...lord, name: 'Dwarf Lord', unitId: 'adgx' });
  await createArt(content, { ...hall, name: 'Hall', kind: 'building' });
  const add = (target, stage, slot, name) => addFile({ content, media }, { ...target, stage, slot, name, data: Readable.from(['x']) });
  const pictures = createPictures({ content, media, reference, blender, script: 'unit_picture.py' });
  const state = async target => pictures.stateOf(await readArt(content, target));
  const game = async () => JSON.parse(await readFile(join(content, 'ui/pictures/pictures.json'), 'utf8')).pictures;
  return { content, media, pictures, add, state, game };
}

test('a unit waits for a pose, a building for its light model', async t => {
  const { pictures, state } = await setup(t);
  assert.equal((await state(lord)).state, 'todo');
  assert.match((await state(lord)).wait, /animation/);
  assert.match((await state(hall)).wait, /light model/);
  await assert.rejects(pictures.make(lord), { status: 409 });
});

test('the picture is made, turned, approved, and only then goes to the game', async t => {
  const { content, pictures, add, state, game } = await setup(t);
  await add(lord, 'animation', 'walk', 'Walk.glb');
  await add(lord, 'animation', 'idle', 'Idle.glb');
  const before = await state(lord);
  assert.deepEqual([before.wait, before.clips, before.view.clip, before.original, before.shown], [null, ['idle', 'walk'], 'idle', '/reference-assets/icons/units/ADGX.png', null]);
  await pictures.make(lord);
  assert.equal((await state(lord)).state, 'review');
  await pictures.make({ ...lord, view: { clip: 'walk', at: 0.5, turn: 210, up: 20 } });
  const now = await state(lord);
  assert.deepEqual([now.version, now.view], ['v002', { clip: 'walk', at: 0.5, turn: 210, up: 20 }]);
  assert.equal((await game())['dwarf-lord'], undefined);

  await approveVersion(content, { ...lord, stage: 'picture', slot: 'card', version: 'v002' });
  const done = await state(lord);
  assert.deepEqual([done.state, done.shown], ['done', '/ui-pictures/dwarf-lord.png']);
  assert.deepEqual((await game())['dwarf-lord'], { art: 'dwarves/adgx', clip: 'walk', at: 0.5, turn: 210, up: 20 });
  assert.deepEqual(await readFile(join(content, 'ui/pictures/dwarf-lord.png')), await readFile(join(content, 'art/dwarves/adgx/picture/card/v002/card.png')));
  assert.equal((await game()).citadel.turn, 315); // the others stay

  await requestVersion(content, { ...lord, stage: 'picture', slot: 'card', note: 'Show the axe' });
  assert.equal((await state(lord)).state, 'retake');
});

test('one that is in the game already is done, and is made again from its own side', async t => {
  const { content, pictures, add, state } = await setup(t);
  await writeFile(join(content, 'ui/pictures/citadel.png'), 'old');
  await add(hall, 'model', 'light', 'hall-light.glb');
  const now = await state(hall);
  assert.deepEqual([now.state, now.shown, now.clips, now.view], ['done', '/ui-pictures/citadel.png', [], { turn: 315, up: 35 }]);
  await pictures.make(hall);
  assert.equal((await state(hall)).state, 'review');
  assert.equal(await readFile(join(content, 'ui/pictures/citadel.png'), 'utf8'), 'old');
});

test('the same building in another style does not take the picture of the match', async t => {
  const { content, state } = await setup(t);
  await createArt(content, { race: 'dwarves', unit: 'citadel', name: 'Citadel', kind: 'building' });
  assert.equal(await state({ race: 'dwarves', unit: 'citadel' }), null);
  await createArt(content, { race: 'dwarves', unit: 'gold-mine', name: 'Gold Mine', kind: 'building' });
  assert.equal(await state({ race: 'dwarves', unit: 'gold-mine' }), null); // no card at all
});

test('it refuses a view that makes no sense, a lost model and a broken tool', async t => {
  const { media, pictures, add } = await setup(t);
  await add(lord, 'animation', 'idle', 'Idle.glb');
  for (const view of [{ turn: 'x' }, { turn: 400 }, { up: 95 }, { at: 2 }, { clip: '../idle' }, { clip: 'death' }]) {
    await assert.rejects(pictures.make({ ...lord, view }), { status: 400 }, JSON.stringify(view));
  }
  await rm(join(media, 'art/dwarves/adgx/animation/idle/v001/Idle.glb'));
  await assert.rejects(pictures.make(lord), { status: 409, message: /not on this PC/ });
  const broken = await setup(t, 'false');
  await broken.add(lord, 'animation', 'idle', 'Idle.glb');
  await assert.rejects(broken.pictures.make(lord), { status: 503 });
});

test('a painted one goes straight into the game, keeps the drawing and says that it is painted', async t => {
  const { content, pictures, add, state, game } = await setup(t);
  const drawing = await sharp({ create: { width: 600, height: 600, channels: 3, background: '#a03020' } }).png().toBuffer();
  assert.deepEqual(await pictures.paint({ ...lord, drawing, author: 'claude' }), { id: 'dwarf-lord', name: 'Dwarf Lord', version: 'v001' }); // it needs no model
  const { width, height } = await sharp(await readFile(join(content, 'ui/pictures/dwarf-lord.png'))).metadata();
  assert.deepEqual([width, height], [256, 256]);
  assert.deepEqual((await game())['dwarf-lord'], { art: 'dwarves/adgx', painted: true });
  const { files } = (await readArt(content, lord)).slots['picture/card'].versions[0];
  assert.deepEqual(files.map(file => file.name), ['card.png', 'drawing.webp']);
  assert.equal((await state(lord)).state, 'review');

  await pictures.paint({ ...hall, drawing });
  assert.deepEqual((await game()).citadel, { art: 'dwarves/hall', turn: 315, up: 35, painted: true }); // the side is kept for a 3D one
  await add(hall, 'model', 'light', 'hall-light.glb');
  assert.deepEqual((await state(hall)).view, { turn: 315, up: 35 });

  await assert.rejects(pictures.paint({ ...lord, drawing: Buffer.from('x') }), { status: 400 });
  await assert.rejects(pictures.paint({ ...lord, unit: 'nobody', drawing }), { status: 404 });
});
