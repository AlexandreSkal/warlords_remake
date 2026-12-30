import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, readdir, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { heroMagicRoute } from '../server/hero-magic.js';
import { itemOrigins, itemPicture, itemSlots, itemsBySlot } from '../public/hero-items.js';
import { matchRoute } from '../public/routes.js';

const content = fileURLToPath(new URL('../../content/', import.meta.url));

async function get(root, pathname) {
  const answer = {};
  answer.handled = await heroMagicRoute(pathname, { content: root, response: {},
    json: (_, status, data) => Object.assign(answer, { status, data }),
    serve: async (_, file, type) => Object.assign(answer, { status: 200, type, body: await readFile(file, 'utf8') }),
    modelTypes: { '.jpg': 'image/jpeg' } });
  return answer;
}

test('the page of all items has its own address', () => {
  assert.equal(matchRoute('/heroes/items').id, 'items');
  assert.equal(matchRoute('/heroes/items/waystone').id, 'item');
});

test('the picture of an item is served, and nothing else of its folder', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-items-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await mkdir(join(root, 'heroes/items/waystone'), { recursive: true });
  await writeFile(join(root, 'heroes/items/waystone/picture.jpg'), 'pixels');
  assert.deepEqual(await get(root, itemPicture('waystone')), { handled: true, status: 200, type: 'image/jpeg', body: 'pixels' });
  assert.equal((await get(root, itemPicture('unknown'))).status, 404);
  assert.equal((await get(root, '/model-assets/heroes/items/waystone/item.json')).handled, false);
});

test('items are grouped in the order of the hero sheet, and one without a known slot is not lost', () => {
  const groups = itemsBySlot([{ id: 'a', slot: 'boots' }, { id: 'b', slot: 'weapon' }, { id: 'c' }, { id: 'd', slot: 'weapon' }]);
  assert.deepEqual(groups.map(({ name, items }) => [name, items.map(({ id }) => id)]),
    [['Weapon', ['b', 'd']], ['Boots', ['a']], ['Without a slot', ['c']]]);
});

test('weapon, shield, standard, helm and armor change the look of the hero, the rest is a picture', () => {
  assert.deepEqual(itemSlots.filter(({ model }) => model).map(({ id }) => id), ['weapon', 'shield', 'standard', 'helm', 'armor']);
});

test('every slot of the hero sheet has an item, each with a picture and no value yet', async () => {
  const root = join(content, 'heroes/items');
  const items = await Promise.all((await readdir(root)).map(async id =>
    ({ id, ...JSON.parse(await readFile(join(root, id, 'item.json'), 'utf8')) })));
  assert.deepEqual(itemsBySlot(items).map(({ id }) => id), itemSlots.map(({ id }) => id));
  assert.equal(items.filter(({ origin }) => origin === 'artifact').length, 24);
  for (const item of items) {
    assert.ok(itemOrigins[item.origin], item.id);
    assert.ok((await stat(join(root, item.id, 'picture.jpg'))).size > 10_000, item.id);
    assert.deepEqual(Object.keys(item).filter(key => /effect|cost|value|bonus|stat|power/i.test(key)), [], item.id);
  }
});
