import { mkdir, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const canvas = page => page.getByRole('group', { name: 'Mechanics map', exact: true });
const cards = page => canvas(page).locator('.map-card');
const choose = (page, name) => canvas(page).getByRole('button', { name });
const chosen = page => page.getByRole('complementary', { name: 'Chosen mechanic' });
const segments = page => page.getByRole('navigation', { name: 'Segments' });
const filter = (page, name) => page.getByRole('group', { name: 'Filters' }).getByRole('button', { name });

const wbc2 = { rule: 'Each worker adds 0.5 per second.', source: 'manual p. 12', certainty: 'confirmed' };
const mechanic = (id, name, extra = {}) => ({ id, name, origin: 'wbc2', decision: 'same', wbc2, firstPlayable: false, unreal: { state: 'none' }, ...extra });
const segment = (id, name, mechanics) => ({ format: 'warlords-mechanics-map', version: 1, segment: id, name, summary: name + ' in one sentence.', mechanics });
const economy = segment('economy', 'Economy', [
  mechanic('mine-income', 'Mine income', { group: 'Mines', unreal: { state: 'done' }, firstPlayable: true }),
  mechanic('dry-mine', 'Dry mine', { group: 'Mines', decision: 'changed', ours: { rule: 'A dry mine pays 25%.', decided: 'T248, 7' },
    values: 'mechanics/conversion', links: ['economy/mine-income', 'match/army-limit'], unreal: { state: 'partial', note: 'Only the count' } }),
  mechanic('trade', 'Trade', { origin: 'aoe2', wbc2: undefined, decision: 'open', question: { text: 'Do caravans exist?', recommendation: 'Not in the first match.' } }),
]);
const match = segment('match', 'Match', [
  mechanic('army-limit', 'Army limit', { decision: 'own', ours: { rule: 'At most 100 units.', decided: 'T248, 20' }, links: ['vision/fog'] }),
  mechanic('surrender', 'Surrender', { decision: 'unused' }), mechanic('teams', 'Teams', { decision: 'later' }),
]);

async function write(hub, files) {
  const folder = join(hub.content, 'mechanics-map');
  await rm(folder, { recursive: true, force: true });
  await mkdir(folder, { recursive: true });
  await mkdir(join(hub.content, 'mechanics'), { recursive: true });
  await writeFile(join(hub.content, 'mechanics', 'conversion.json'), '{}');
  for (const [name, value] of Object.entries(files)) await writeFile(join(folder, name + '.json'), typeof value === 'string' ? value : JSON.stringify(value));
}
async function open(page, hub, files = { economy, match }, query = '') {
  await write(hub, files);
  await page.goto('/game/mechanics' + query);
}

test('the map groups every mechanic by segment, with decision and state in words', async ({ page, hub }) => {
  await write(hub, { economy, match });
  await page.goto('/');
  await page.getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: 'Mechanics map' }).click();
  await expect(page.getByRole('heading', { level: 1, name: 'Mechanics map' })).toBeVisible();
  await expect(cards(page)).toHaveCount(6);
  await expect(canvas(page).getByRole('heading')).toHaveText(['Economy', 'Match']);
  await expect(choose(page, 'Dry mine, Changed, partly in Unreal')).toBeVisible();
  await expect(choose(page, 'Surrender, Not used, not in Unreal')).toContainText('Not used');
  await expect(segments(page).getByRole('button', { name: /Economy/ })).toContainText('1 done · 1 partial · 1 none');
  await expect(segments(page).getByRole('button', { name: /Economy/ })).toContainText('1 open');
  await expect(segments(page).getByText('Not written yet: construction')).toBeVisible();
  await expect(page.getByRole('alert')).toHaveCount(0);
  const frame = await canvas(page).boundingBox();
  for (const box of await Promise.all((await cards(page).all()).map(entry => entry.boundingBox()))) {
    expect(box.x).toBeGreaterThanOrEqual(frame.x);
    expect(box.x + box.width).toBeLessThanOrEqual(frame.x + frame.width);
    expect(box.y + box.height).toBeLessThanOrEqual(frame.y + frame.height);
  }
});

test('a chosen card shows both rules, its source and values, and lights what it links to', async ({ page, hub }) => {
  await open(page, hub);
  await expect(canvas(page).locator('.tree-line')).toHaveCount(0);
  await choose(page, /^Dry mine/).click();
  await expect(chosen(page).getByRole('heading', { name: 'Dry mine' })).toBeVisible();
  const [theirs, ours] = [chosen(page).getByRole('region', { name: 'WBC2 reference' }), chosen(page).getByRole('region', { name: 'Warlords (new)' })];
  await expect(theirs).toContainText('Each worker adds 0.5 per second.');
  await expect(theirs).toContainText('manual p. 12');
  await expect(ours).toContainText('A dry mine pays 25%.');
  await expect(ours).toContainText('T248, 7');
  await expect(ours).toContainText('In our game: Yes, with our own changes.');
  await expect(ours).toContainText('In Unreal: Partly. Only the count');
  const [left, right] = [await theirs.boundingBox(), await ours.boundingBox()];
  expect(left.y).toBe(right.y);
  expect(right.x).toBeGreaterThan(left.x);
  await expect(chosen(page).getByRole('link', { name: 'mechanics/conversion' })).toHaveAttribute('href', '/mechanics/conversion');
  await expect(canvas(page).locator('.map-card.tree-lit')).toHaveCount(3);
  await expect(canvas(page).locator('.tree-line')).toHaveCount(2);
  await expect(page).toHaveURL(/\/game\/mechanics\?at=economy\/dry-mine$/);

  await chosen(page).getByRole('button', { name: 'Match · Army limit' }).click();
  await expect(chosen(page).getByRole('heading', { name: 'Army limit' })).toBeVisible();
  await expect(chosen(page).getByRole('button', { name: 'Economy · Dry mine' })).toBeVisible();
  await expect(chosen(page).getByText('vision/fog (not written yet)')).toBeVisible();
  await page.reload();
  await expect(chosen(page).getByRole('heading', { name: 'Army limit' })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(chosen(page)).toBeHidden();
  await expect(canvas(page).locator('.tree-line')).toHaveCount(0);
});

test('attributes are a segment of the map, and the old pages lead to it', async ({ page, hub }) => {
  const attributes = segment('attributes', 'Attributes', [mechanic('health-skill', 'Health', { group: 'Hero skills', values: 'attributes/health-skill' })]);
  await write(hub, { economy, match, attributes });
  await mkdir(join(hub.content, 'attributes'), { recursive: true });
  await writeFile(join(hub.content, 'attributes', 'health-skill.json'),
    JSON.stringify({ format: 'warlords-attribute', version: 1, id: 'health-skill', name: 'Health', kind: 'hero-skill', summary: 'More hits.' }));
  await page.goto('/attributes');
  await expect(page).toHaveURL(/\/game\/mechanics\?in=attributes$/);
  await expect(canvas(page).getByRole('heading', { name: 'Attributes' })).toBeInViewport();
  await choose(page, /^Health/).click();
  await chosen(page).getByRole('link', { name: 'attributes/health-skill' }).click();
  await expect(page.getByRole('heading', { level: 1, name: 'Health' })).toBeVisible();
  await page.getByRole('link', { name: 'Back to the Mechanics map' }).click();
  await expect(chosen(page).getByRole('heading', { name: 'Health' })).toBeVisible();

  for (const [old, now] of [['/mechanics', ''], ['/systems', ''], ['/mechanics/combat', '?in=combat'], ['/systems/economy', '?in=economy'], ['/mechanics/progression', '?in=heroes']]) {
    await page.goto(old);
    await expect(page).toHaveURL(new RegExp('/game/mechanics' + now.replace('?', '\\?') + '$'));
    await expect(page.getByRole('heading', { level: 1, name: 'Mechanics map' })).toBeVisible();
  }
  const menu = page.getByRole('navigation', { name: 'Main navigation' });
  await expect(menu.getByRole('link', { name: 'Mechanics', exact: true })).toHaveCount(0);
  await expect(menu.getByRole('link', { name: 'Attributes' })).toHaveCount(0);
});

test('open questions are one press away, and filters and search combine', async ({ page, hub }) => {
  await open(page, hub);
  await filter(page, 'Open question 1').click();
  await expect(cards(page)).toHaveCount(1);
  await expect(page.getByRole('status').filter({ hasText: 'mechanics' })).toHaveText('1 of 6 mechanics');
  await choose(page, /^Trade/).click();
  await expect(chosen(page)).toContainText('Do caravans exist?');
  await expect(chosen(page)).toContainText('Not in the first match.');
  await expect(chosen(page).getByRole('region', { name: 'WBC2 reference' })).toContainText('WBC2 has nothing like it.');
  await expect(chosen(page).getByRole('region', { name: 'Warlords (new)' })).toContainText('In our game: Not decided yet.');
  await expect(chosen(page).getByRole('region', { name: 'Warlords (new)' })).toContainText('In Unreal: Not yet.');
  await page.reload();
  await expect(filter(page, 'Open question 1')).toHaveAttribute('aria-pressed', 'true');
  await expect(cards(page)).toHaveCount(1);
  await filter(page, 'Changed 1').click();
  await expect(cards(page)).toHaveCount(2);
  await filter(page, 'Partly in Unreal 1').click();
  await expect(cards(page)).toHaveCount(1);
  // A linked mechanic that the filter hides can still be opened.
  await choose(page, /^Dry mine/).click();
  await chosen(page).getByRole('button', { name: 'Match · Army limit' }).click();
  await expect(cards(page)).toHaveCount(6);
  await page.getByRole('searchbox', { name: 'Search mechanics' }).fill('mine');
  await expect(cards(page)).toHaveCount(2);
  await page.getByRole('searchbox', { name: 'Search mechanics' }).fill('nothing at all');
  await expect(page.getByText('No mechanic matches.')).toBeVisible();
  await page.getByRole('button', { name: 'Show all' }).click();
  await expect(cards(page)).toHaveCount(6);
  await filter(page, 'First match 1').click();
  await expect(cards(page)).toHaveCount(1);
});

test('the canvas works by mouse and by keyboard', async ({ page, hub }) => {
  await open(page, hub);
  const first = choose(page, /^Mine income/);
  const before = await first.boundingBox();
  await page.mouse.move(before.x + 20, before.y + 20);
  await page.mouse.down();
  await page.mouse.move(before.x + 80, before.y + 50, { steps: 4 });
  await page.mouse.up();
  const after = await first.boundingBox();
  expect(Math.round(after.x - before.x)).toBe(60);
  await expect(chosen(page)).toBeHidden();
  await page.getByRole('button', { name: 'Zoom out' }).click();
  expect((await first.boundingBox()).width).toBeLessThan(after.width);
  await page.getByRole('button', { name: 'Fit', exact: true }).click();
  expect(Math.round((await first.boundingBox()).x)).toBe(Math.round(before.x));

  // One Tab stop for the cards; the arrow keys walk them.
  await page.getByRole('button', { name: 'Zoom in' }).focus();
  await page.keyboard.press('Tab');
  await expect(first).toBeFocused();
  await page.keyboard.press('ArrowRight');
  await expect(first).not.toBeFocused();
  await expect(canvas(page).locator('.map-card:focus')).toHaveCount(1);
  await page.keyboard.press('Enter');
  await expect(chosen(page)).toBeVisible();
  await expect(canvas(page).locator('[aria-pressed=true]')).toBeFocused();

  await segments(page).getByRole('button', { name: /Match/ }).click();
  const [frame, title] = [await canvas(page).boundingBox(), await canvas(page).getByRole('heading', { name: 'Match' }).boundingBox()];
  expect(title.x).toBeGreaterThanOrEqual(frame.x);
  expect(title.y).toBeGreaterThanOrEqual(frame.y);
});

test('files are read on each load; a broken one is named and the rest still shows', async ({ page, hub }) => {
  await open(page, hub, { economy, match: '{' });
  await expect(cards(page)).toHaveCount(3);
  await expect(page.getByRole('alert')).toContainText('1 problem in the files');
  await expect(page.getByRole('alert')).toContainText('mechanics-map/match.json');
  await expect(page.getByRole('alert')).toContainText('Invalid JSON');
  await write(hub, { match: segment('match', 'Match', [...match.mechanics, mechanic('odd', 'Odd one', { decision: 'maybe' })]) });
  await page.reload();
  await expect(cards(page)).toHaveCount(3);
  await expect(page.getByRole('alert')).toContainText('Odd one: Use one of');
  await write(hub, {});
  await page.reload();
  await expect(page.getByText('No segment is written yet.')).toBeVisible();
});

test.describe('on a phone', () => {
  test.use({ viewport: { width: 390, height: 800 }, isMobile: true, hasTouch: true });

  test('the cards open readable, a tap shows the rules, and two fingers zoom', async ({ page, hub }) => {
    await open(page, hub);
    const first = choose(page, /^Mine income/);
    expect((await first.boundingBox()).width).toBeGreaterThan(140);
    const small = await page.evaluate(() => [...document.querySelectorAll('main button')]
      .filter(node => !node.closest('.map-card') && node.checkVisibility() && node.getBoundingClientRect().height < 44).map(node => node.textContent));
    expect(small).toEqual([]);

    const touch = await page.context().newCDPSession(page);
    const frame = await canvas(page).boundingBox();
    const [x, y] = [frame.x + frame.width / 2, frame.y + frame.height / 2];
    const fingers = apart => [{ x: x - apart, y, id: 1 }, { x: x + apart, y, id: 2 }];
    const before = await first.boundingBox();
    await touch.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: fingers(40) });
    await touch.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: fingers(60) });
    await touch.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: fingers(80) });
    await touch.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await expect.poll(async () => (await first.boundingBox()).width / before.width).toBeGreaterThan(1.5);
    await expect(chosen(page)).toBeHidden();

    await page.getByRole('button', { name: 'Fit', exact: true }).tap();
    await choose(page, /^Dry mine/).tap();
    await expect(chosen(page).getByRole('heading', { name: 'Dry mine' })).toBeInViewport();
    await expect(chosen(page).getByRole('region', { name: 'Warlords (new)' })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
    await chosen(page).getByRole('button', { name: 'Show on the map' }).tap();
    await expect(choose(page, /^Dry mine/)).toBeInViewport();
  });
});
