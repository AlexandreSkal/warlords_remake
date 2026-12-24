import { expect, test } from './hub-fixture.js';
import { newArt, send } from './art-helpers.js';

const tree = page => page.getByRole('group', { name: 'Genealogy', exact: true });
const choose = (page, name) => tree(page).getByRole('button', { name, exact: false });
const chosen = page => page.getByRole('complementary', { name: 'Chosen version' });
const cards = page => tree(page).locator('.tree-card');
const lines = page => tree(page).locator('.tree-line');

// Two concept options; the first is refined and becomes an axe with views and a model.
async function family(page, unit) {
  await newArt(page, unit, unit);
  await send(page, unit, 'concept/option-a');
  await send(page, unit, 'concept/option-b');
  await send(page, unit, 'concept/character', { from: 'concept/option-a@v001' });
  await send(page, unit, 'concept/character', { basedOn: 'v001' });
  await send(page, unit, 'concept/axe', { from: 'concept/character@v002' });
  await send(page, unit, 'model/axe', { from: 'concept/axe@v001', name: 'axe.glb' });
  await send(page, unit, 'animation/walk');
  await page.goto('/production/art/rangers/' + unit + '/tree');
}

test('the genealogy joins options, refined concept and parts, left to right', async ({ page }) => {
  await family(page, 'cooper');
  await expect(page.getByRole('heading', { level: 1, name: 'cooper · Genealogy' })).toBeVisible();
  await expect(cards(page)).toHaveCount(6);
  await expect(lines(page)).toHaveCount(3);
  const left = async name => (await choose(page, name).boundingBox()).x;
  expect(await left('concept option-a VA01')).toBeLessThan(await left('concept character VA03'));
  expect(await left('concept character VA03')).toBeLessThan(await left('concept axe VA01'));
  expect(await left('concept axe VA01')).toBeLessThan(await left('model axe VA01'));
  await expect(choose(page, 'model axe VA01')).toContainText('3D model');
  await expect(choose(page, 'animation walk v001, In review, origin unknown')).toBeVisible();
  // Everything is inside the frame when it opens.
  const frame = await tree(page).boundingBox();
  for (const box of await Promise.all((await cards(page).all()).map(card => card.boundingBox()))) {
    expect(box.x).toBeGreaterThanOrEqual(frame.x);
    expect(box.x + box.width).toBeLessThanOrEqual(frame.x + frame.width);
    expect(box.y + box.height).toBeLessThanOrEqual(frame.y + frame.height);
  }
  await page.getByRole('link', { name: /Back to cooper art/ }).click();
  await page.getByRole('link', { name: 'Genealogy of this unit' }).click();
  await expect(cards(page)).toHaveCount(6);
});

test('choosing a card lights its lineage and shows where it came from', async ({ page }) => {
  await family(page, 'fletcher');
  await expect(chosen(page).getByText('Choose a card to see it')).toBeVisible();
  await choose(page, 'concept axe VA01').click();
  await expect(tree(page).locator('.tree-card.tree-lit')).toHaveCount(4);
  await expect(tree(page).locator('.tree-line.tree-lit')).toHaveCount(3);
  await expect(chosen(page).getByRole('heading', { name: 'concept/axe VA01' })).toBeVisible();
  await expect(chosen(page).getByRole('img', { name: 'axe VA01' })).toBeVisible();
  await expect(chosen(page).getByText('Made from:')).toBeVisible();
  await expect(chosen(page).getByText('null')).toHaveCount(0);
  await chosen(page).getByRole('button', { name: 'model/axe VA01' }).click();
  await expect(chosen(page).getByRole('heading', { name: 'model/axe VA01' })).toBeVisible();
  await expect(page).toHaveURL(/tree\?at=model\/axe@v001$/);
  await page.reload();
  await expect(chosen(page).getByRole('heading', { name: 'model/axe VA01' })).toBeVisible();
  await page.getByRole('button', { name: 'Fit', exact: true }).click();
  await choose(page, 'animation walk v001').click();
  await expect(chosen(page).getByText('Origin unknown: nothing was recorded.')).toBeVisible();
});

test('older versions open for one slot or for all', async ({ page }) => {
  await family(page, 'tanner');
  await tree(page).getByRole('button', { name: 'Show all versions of concept/character' }).click();
  await expect(cards(page)).toHaveCount(7);
  await expect(choose(page, 'concept character VA02')).toBeVisible();
  await tree(page).getByRole('button', { name: 'Show only the latest version of concept/character' }).click();
  await expect(cards(page)).toHaveCount(6);
  await page.getByLabel('Show all versions', { exact: true }).check();
  await expect(cards(page)).toHaveCount(7);
});

test('the owner approves, sends back and deletes from the genealogy', async ({ page }) => {
  await family(page, 'potter');
  await choose(page, 'concept axe VA01').click();
  await chosen(page).getByRole('button', { name: 'Approve VA01' }).click();
  await expect(choose(page, 'concept axe VA01, Approved')).toBeVisible();
  await expect(choose(page, 'concept character VA03, Used')).toBeVisible();
  await expect(choose(page, 'concept option-a VA01, Used')).toBeVisible();
  await expect(choose(page, 'concept option-b VB01, In review')).toBeVisible();
  await expect(chosen(page).getByRole('button', { name: 'Approve VA01' })).toHaveCount(0);

  await chosen(page).getByRole('button', { name: 'Request new version' }).click();
  await chosen(page).getByLabel('What should change?').fill('Longer haft');
  await chosen(page).getByRole('button', { name: 'Send request' }).click();
  await expect(chosen(page).getByText('Requested: Longer haft')).toBeVisible();
  await chosen(page).getByRole('button', { name: 'Details' }).click();
  await expect(page.getByRole('dialog', { name: 'Details of concept/axe VA01' }).getByText('Longer haft · open')).toBeVisible();
  await page.keyboard.press('Escape');

  page.on('dialog', dialog => void dialog.accept());
  await chosen(page).getByRole('button', { name: 'Delete VA01' }).click();
  await expect(cards(page)).toHaveCount(5);
  // The model keeps its origin through the deleted concept.
  await choose(page, 'model axe VA01').click();
  await expect(chosen(page).getByRole('button', { name: 'concept/character VA03' })).toBeVisible();
});

test('the canvas moves by dragging, zooms by wheel and buttons, and works by keyboard', async ({ page }) => {
  await family(page, 'mercer');
  const card = choose(page, 'concept axe VA01');
  const before = await card.boundingBox();
  // A drag that starts on a card moves the canvas and does not choose it.
  await page.mouse.move(before.x + 20, before.y + 20);
  await page.mouse.down();
  await page.mouse.move(before.x + 80, before.y + 50, { steps: 4 });
  await page.mouse.up();
  const after = await card.boundingBox();
  expect(Math.round(after.x - before.x)).toBe(60);
  expect(Math.round(after.y - before.y)).toBe(30);
  await expect(chosen(page).getByText('Choose a card to see it')).toBeVisible();

  const point = { x: after.x + 10, y: after.y + 10 };
  await page.mouse.move(point.x, point.y);
  await page.mouse.wheel(0, -300);
  await expect.poll(async () => (await card.boundingBox()).width).toBeGreaterThan(after.width * 1.2);
  const zoomed = await card.boundingBox();
  expect(zoomed.x).toBeLessThanOrEqual(point.x);
  expect(zoomed.x + zoomed.width).toBeGreaterThan(point.x);
  await page.getByRole('button', { name: 'Zoom out' }).click();
  expect((await card.boundingBox()).width).toBeLessThan(zoomed.width);
  await page.getByRole('button', { name: 'Fit', exact: true }).click();
  expect(Math.round((await card.boundingBox()).x)).toBe(Math.round(before.x));

  for (let step = 0; step < 8; step += 1) await page.getByRole('button', { name: 'Zoom in' }).click();
  await page.getByLabel('Show all versions', { exact: true }).focus();
  for (let step = 0; step < 6; step += 1) await page.keyboard.press('Tab');
  const focused = tree(page).locator('.tree-choose:focus');
  await expect(focused).toHaveCount(1);
  const [box, frame] = [await focused.boundingBox(), await tree(page).boundingBox()];
  expect(box.x + box.width / 2).toBeGreaterThan(frame.x);
  expect(box.x + box.width / 2).toBeLessThan(frame.x + frame.width);
  await page.keyboard.press('Enter');
  await expect(focused).toHaveAttribute('aria-pressed', 'true');

  await page.setViewportSize({ width: 390, height: 800 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
  await expect(chosen(page)).toBeVisible();
});

test('the genealogy of a unit without art says so', async ({ page }) => {
  await newArt(page, 'nobody', 'Nobody');
  await page.goto('/production/art/rangers/nobody/tree');
  await expect(page.getByText('No art yet.')).toBeVisible();
  await page.goto('/production/art/rangers/ghost/tree');
  await expect(page.getByRole('heading', { name: 'Page not found' })).toBeVisible();
});
