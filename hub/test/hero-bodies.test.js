import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { addFile, approveVersion, createArt } from '../server/art.js';
import { heroBodies } from '../server/hero-bodies.js';
import { validateRaceStyle } from '../server/race-style.js';

const png = Buffer.from('89504e470d0a1a0a', 'hex');
const style = JSON.parse(await readFile(new URL('../../content/art/dwarves/style.json', import.meta.url), 'utf8'));
const bodies = [
  { id: 'warrior', name: 'Warrior', summary: 'Gold and steel.', art: 'dwarf-hero', portraits: ['option-a', 'option-b'] },
  { id: 'elder', name: 'Elder', summary: 'A long robe.', art: 'dwarf-hero-elder', portraits: ['option-c'] },
];

async function setup(t, heroes = bodies) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-bodies-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const content = join(directory, 'content');
  await mkdir(join(content, 'art/dwarves'), { recursive: true });
  await writeFile(join(content, 'art/dwarves/style.json'), JSON.stringify({ ...style, heroBodies: heroes }));
  await createArt(content, { race: 'dwarves', unit: 'dwarf-hero', name: 'Dwarf Hero' });
  await createArt(content, { race: 'dwarves', unit: 'dwarf-infantry', name: 'Dwarf Infantry' });
  await createArt(content, { race: 'dwarves', unit: 'hero-portraits', name: 'Portraits', kind: 'screen' });
  const add = (slot, title) => addFile({ content, media: join(directory, 'media') },
    { race: 'dwarves', unit: 'hero-portraits', stage: 'concept', slot, title, name: 'portrait.png', data: png });
  await add('option-a', 'Old Warrior');
  await add('option-a');
  await add('option-b', 'Young Warrior');
  return { content };
}

test('a hero has several bodies, each with art and portraits of its own', async t => {
  const { content } = await setup(t);
  await approveVersion(content, { race: 'dwarves', unit: 'hero-portraits', stage: 'concept', slot: 'option-a', version: 'v001' });
  const found = await heroBodies(content, { race: 'dwarves', unit: 'dwarf-hero' });
  assert.equal(found.body, 'warrior');
  assert.deepEqual(found.bodies.map(body => [body.id, body.made]), [['warrior', true], ['elder', false]]);
  assert.deepEqual(found.bodies[0].portraits, [
    { slot: 'option-a', name: 'Old Warrior', url: '/art-media/dwarves/hero-portraits/concept/option-a/v001/portrait.png' }, // the approved one
    { slot: 'option-b', name: 'Young Warrior', url: '/art-media/dwarves/hero-portraits/concept/option-b/v001/portrait.png' },
  ]);
  assert.deepEqual(found.bodies[1].portraits, []); // named, but nobody drew it yet
});

test('a unit that is no hero body has none', async t => {
  const { content } = await setup(t);
  assert.deepEqual(await heroBodies(content, { race: 'dwarves', unit: 'dwarf-infantry' }), { body: null, bodies: [] });
  assert.deepEqual(await heroBodies(content, { race: 'elves', unit: 'dwarf-hero' }), { body: null, bodies: [] });
});

test('a list of bodies must be whole: ids, art and portraits once each', () => {
  const errors = heroes => validateRaceStyle({ ...style, heroBodies: heroes }, 'dwarves').join();
  assert.equal(errors(bodies), '');
  assert.match(errors([bodies[0], { ...bodies[1], id: 'warrior' }]), /heroBodies/);
  assert.match(errors([bodies[0], { ...bodies[1], art: 'dwarf-hero' }]), /heroBodies/);
  assert.match(errors([bodies[0], { ...bodies[1], portraits: ['option-a'] }]), /heroBodies/);
  assert.match(errors([{ ...bodies[0], portraits: '../x' }]), /heroBodies/);
  assert.match(errors([{ ...bodies[0], summary: '' }]), /heroBodies/);
});

test('the three bodies of the Dwarf hero have four portraits each (T598)', () => {
  assert.deepEqual(style.heroBodies.map(body => [body.art, body.portraits.length]),
    [['dwarf-hero', 4], ['dwarf-hero-axe-woman', 4], ['dwarf-hero-rune-elder', 4]]);
});
