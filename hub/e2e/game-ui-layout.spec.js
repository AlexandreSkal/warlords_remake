import { cp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const contentUi = hub => join(hub.feedback, '../ui');

test('the Classic UI layout draws both resolutions, the key table and the in-game captures', async ({ page, request, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), contentUi(hub), { recursive: true });
  await page.goto('/game/ui');
  await page.getByRole('link', { name: 'Classic UI layout' }).click();
  await expect(page).toHaveURL(/\/game\/ui\/layout$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Classic UI layout');
  await expect(page.getByRole('status')).toContainText('Approved by the owner (T120)');

  for (const [id, width, height] of [['1920x1080', 1920, 1080], ['1280x720', 1280, 720]]) {
    const wireframe = page.getByRole('group', { name: 'HUD at ' + id });
    await expect(wireframe).toHaveAttribute('viewBox', `0 0 ${width} ${height}`);
    await expect(wireframe.getByRole('link')).toHaveCount(17);
  }
  const big = page.getByRole('figure', { name: /1920x1080/ });
  await big.getByRole('link', { name: 'Command grid' }).click();
  await expect(page).toHaveURL(/#region-command-grid$/);
  const grid = page.locator('#region-command-grid');
  await expect(grid).toBeFocused();
  await expect(grid.getByRole('row', { name: /1920x1080/ })).toContainText('728, 804');
  await expect(grid.getByRole('row', { name: /1280x720/ })).toContainText('172 × 172');
  await expect(grid.getByRole('link', { name: /WBC2: Command buttons/ })).toHaveAttribute('href', '/reference/ui#screen-hud-hero');

  const selection = page.locator('#region-selection-panel');
  for (const state of ['Single unit', 'Group', 'Building', 'Mine']) {
    await expect(selection.getByRole('heading', { name: state, exact: true })).toBeVisible();
  }
  await expect(page.locator('#region-open-ground')).toContainText('No WBC2 region');

  const keys = page.getByRole('table', { name: 'Keys' });
  await expect(keys.getByRole('row')).toHaveCount(33);
  await expect(keys.getByRole('row', { name: /^Ctrl\+D/ })).toContainText('Destroy');
  await expect(keys.getByRole('row', { name: /^Tab/ })).toContainText('Next production building');
  await expect(keys).not.toContainText('F1');

  const compare = page.getByRole('table', { name: 'Before T120, Classic UI, WBC2 and AoE2' });
  await expect(compare.getByRole('row')).toHaveCount(18);

  const shots = page.getByRole('region', { name: 'In game' });
  const hero = shots.getByRole('img', { name: /1920x1080: Hero selected/ });
  await expect(hero).toBeVisible();
  expect(await hero.evaluate(node => node.naturalWidth)).toBe(1920);
  expect(await shots.getByRole('img', { name: /1280x720: Hero selected/ }).evaluate(node => node.naturalWidth)).toBe(1280);

  const questions = page.getByRole('region', { name: 'Open questions' }).getByRole('listitem');
  await expect(questions).toHaveCount(4);

  for (const path of ['/ui-assets/layout.json', '/ui-assets/../layout.json', '/ui-assets/missing.png']) {
    expect((await request.get(path)).status(), path).toBe(404);
  }
});

test('the layout page says so when the proposal file is missing', async ({ page, hub }) => {
  await rm(join(contentUi(hub), 'layout.json'), { force: true });
  await page.goto('/game/ui/layout');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Classic UI layout');
  await expect(page.locator('main')).toContainText('No layout yet');
});

test('the layout page fits a 360 px screen without page-wide scrolling', async ({ page, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), contentUi(hub), { recursive: true });
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto('/game/ui/layout');
  await expect(page.getByRole('group', { name: 'HUD at 1920x1080' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
});
