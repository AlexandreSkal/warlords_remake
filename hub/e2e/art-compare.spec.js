import { expect, test } from './hub-fixture.js';
import { newArt, openSections, send } from './art-helpers.js';

const compare = '/production/art/compare';
const sentinel = 'rangers/units/moss-sentinel/';
const model = scope => scope.getByLabel('Interactive 3D model');
const width = async locator => (await locator.boundingBox()).width;

test('the menu keeps every art page in one Art group', async ({ page }) => {
  await page.goto('/production/art');
  const group = page.locator('#hub-nav section[data-label="Art"]');
  await expect(group.getByRole('link')).toHaveText(['Flow', 'Art pipeline', 'Art flow', 'Shared parts', 'Upgrades', 'Art compare']);
  await expect(page.locator('.breadcrumb li')).toHaveText(['Home', 'Studio', 'Art', 'Art pipeline']);
  await group.getByRole('link', { name: 'Art compare' }).click();
  await expect(page).toHaveURL(new RegExp(compare));
  await expect(page.getByRole('dialog', { name: 'Art compare' })).toBeVisible();
});

test('the comparison fills the screen and shares it equally between one and four items', async ({ page }) => {
  await page.setViewportSize({ width: 1600, height: 900 });
  await page.goto(compare + '?item=' + sentinel + 'wbc2');
  const dialog = page.getByRole('dialog', { name: 'Art compare' });
  const items = dialog.getByRole('group', { name: /^Item \d$/ });
  await expect(items).toHaveCount(1);
  await expect(items.first().getByRole('img')).toHaveAttribute('src', '/reference-assets/sheets/rangers/moss-sentinel-portrait.png');
  await expect.poll(() => items.first().getByRole('img').evaluate(node => node.naturalWidth)).toBeGreaterThan(0);
  const box = await dialog.boundingBox();
  expect(box.width).toBeGreaterThan(1500);
  expect(box.height).toBeGreaterThan(850);

  const add = dialog.getByRole('button', { name: 'Add item' });
  for (const count of [2, 3, 4]) {
    await add.click();
    await expect(items).toHaveCount(count);
    const widths = await Promise.all((await items.all()).map(width));
    for (const value of widths) {
      expect(Math.abs(value - widths[0])).toBeLessThan(2);
      expect(value * count).toBeGreaterThan(1400);
    }
  }
  await expect(add).toBeDisabled();
  await expect(model(items.nth(1))).toBeVisible();
  // The picture area uses the height that is left.
  expect((await model(items.nth(1)).boundingBox()).height).toBeGreaterThan(400);
  await items.nth(3).getByRole('button', { name: 'Remove' }).click();
  await expect(items).toHaveCount(3);
  await expect(add).toBeEnabled();
});

test('each item is chosen by race, type, name, what to show and version, and the address keeps it', async ({ page }) => {
  await page.goto(compare + '?item=' + sentinel + 'wbc2&item=' + sentinel + 'model');
  const dialog = page.getByRole('dialog', { name: 'Art compare' });
  const second = dialog.getByRole('group', { name: 'Item 2' });
  await expect(model(second)).toBeVisible();
  await second.getByText('Change', { exact: true }).click();
  await expect(second.getByLabel('Race')).toHaveValue('rangers');
  await second.getByLabel('Name').selectOption({ label: 'Scout' });
  // Choosing another unit keeps what is shown.
  await expect(second.getByLabel('Show')).toHaveValue('model');
  // One file leaves nothing to pick.
  await expect(second.getByLabel('Version')).toHaveCount(0);
  await expect(model(second)).toBeVisible();
  await second.getByLabel('Show').selectOption({ label: 'Concept' });
  await expect(second.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/scout/concept/body/v001/body.png');
  await second.getByLabel('Version').selectOption({ label: 'v002' });
  await expect(second.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/scout/concept/body/v002/body.png');
  await expect(model(second)).toHaveCount(0);
  await expect(page).toHaveURL(/item=rangers\/units\/scout\/concept\/concept\/body\/v002\/body.png/);

  await page.reload();
  await expect(dialog.getByRole('group', { name: 'Item 2' }).getByRole('img')).toHaveAttribute('src', /concept\/body\/v002\//);
  await expect(dialog.getByRole('group', { name: 'Item 1' }).getByRole('img')).toBeVisible();

  await second.getByText('Change', { exact: true }).click();
  await second.getByLabel('Type').selectOption('buildings');
  await expect(second.getByLabel('Name').locator('option')).toContainText(['Crystal Mine']);
});

test('what a unit does not have is said, and closing leaves a way back', async ({ page }) => {
  await page.goto(compare + '?item=rangers/units/ghost/model&item=' + sentinel + 'model');
  const dialog = page.getByRole('dialog', { name: 'Art compare' });
  await expect(dialog.getByRole('group', { name: 'Item 1' }).getByText('This unit is not in the Hub.')).toBeVisible();
  await expect(model(dialog.getByRole('group', { name: 'Item 2' }))).toBeVisible();
  const second = dialog.getByRole('group', { name: 'Item 2' });
  await second.getByText('Change', { exact: true }).click();
  await expect(second.getByLabel('Show').locator('option', { hasText: 'Concept' })).toBeEnabled();
  await expect(second.getByLabel('Show').locator('option', { hasText: 'Views' })).toBeDisabled();
  await dialog.getByRole('button', { name: 'Close' }).click();
  await expect(dialog).toHaveCount(0);
  await page.getByRole('button', { name: 'Open the comparison' }).click();
  await expect(model(dialog.getByRole('group', { name: 'Item 2' }))).toBeVisible();
});

test('models turn together until the owner says otherwise', async ({ page }) => {
  await page.goto(compare + '?item=' + sentinel + 'model&item=rangers/units/scout/model');
  const dialog = page.getByRole('dialog', { name: 'Art compare' });
  const [first, second] = [model(dialog.getByRole('group', { name: 'Item 1' })), model(dialog.getByRole('group', { name: 'Item 2' }))];
  await expect(first).toBeVisible();
  await expect(second).toBeVisible();
  const angles = () => Promise.all([first, second].map(canvas => canvas.getAttribute('data-angle')));
  await dialog.getByRole('button', { name: 'Side', exact: true }).click();
  expect(await angles()).toEqual(['90', '90']);
  await first.focus();
  await first.press('ArrowRight');
  const [turned, followed] = await angles();
  expect(turned).not.toBe('90');
  expect(followed).toBe(turned);
  await dialog.getByLabel('Turn together').uncheck();
  await first.press('ArrowRight');
  expect((await angles())[1]).toBe(followed);
  expect((await angles())[0]).not.toBe(turned);
});

test('Open 3D view takes almost the whole screen and gives the focus back', async ({ page }) => {
  await page.setViewportSize({ width: 1600, height: 900 });
  await page.goto('/production/art/rangers/moss-sentinel');
  await openSections(page);
  const card = page.getByRole('article', { name: 'model/assembled' });
  await card.getByRole('button', { name: 'Open 3D view' }).click();
  const dialog = page.getByRole('dialog', { name: /^3D view/ });
  await expect(model(dialog)).toBeVisible();
  const box = await model(dialog).boundingBox();
  expect(box.width).toBeGreaterThan(1500);
  expect(box.height).toBeGreaterThan(700);
  await expect(model(card)).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(card.getByRole('button', { name: 'Open 3D view' })).toBeFocused();
});

test('Compare on a card shows only what was chosen: the 3D model, the picture or the game', async ({ page }) => {
  await newArt(page, 'comparer', 'Comparer');
  for (let i = 0; i < 2; i += 1) {
    await send(page, 'comparer', 'model/assembled', { name: 'front.png' });
    await send(page, 'comparer', 'model/assembled', { name: 'in-game.png', version: 'v00' + (i + 1) });
  }
  // The second version gets a real model; the first has none.
  await page.evaluate(async () => {
    const glb = await (await fetch('/art-media/rangers/scout/model/body/v001/body.glb')).arrayBuffer();
    const response = await fetch('/api/art/rangers/comparer/model/assembled/files?name=body.glb&version=v002',
      { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: glb });
    if (!response.ok) throw new Error(await response.text());
  });
  await page.reload();
  await openSections(page);
  await page.getByRole('article', { name: 'model/assembled' }).getByRole('button', { name: 'Compare' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare model/assembled' });
  await expect(dialog.getByLabel('What to compare')).toHaveValue('model');
  await expect(model(dialog)).toHaveCount(1);
  await expect(dialog.getByText('No 3D model in v001.')).toBeVisible();
  await expect(dialog.getByRole('img')).toHaveCount(0);
  await expect(dialog.getByRole('button', { name: 'Wipe' })).toBeDisabled();

  await dialog.getByLabel('What to compare').selectOption({ label: 'In game' });
  await expect(dialog.getByRole('img')).toHaveCount(2);
  await expect(dialog.getByRole('img', { name: 'Left v001' })).toHaveAttribute('src', /v001\/in-game\.png$/);
  await expect(model(dialog)).toHaveCount(0);
  await dialog.getByLabel('What to compare').selectOption({ label: 'Picture' });
  await expect(dialog.getByRole('img', { name: 'Right v002' })).toHaveAttribute('src', /v002\/front\.png$/);
  await expect(dialog.getByRole('button', { name: 'Wipe' })).toBeEnabled();
});

test('the comparison works on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto(compare + '?item=' + sentinel + 'wbc2&item=' + sentinel + 'model');
  const dialog = page.getByRole('dialog', { name: 'Art compare' });
  await expect(model(dialog)).toBeVisible();
  expect(await dialog.evaluate(node => node.scrollWidth - node.clientWidth)).toBeLessThanOrEqual(0);
  expect((await model(dialog).boundingBox()).width).toBeGreaterThan(300);
});
