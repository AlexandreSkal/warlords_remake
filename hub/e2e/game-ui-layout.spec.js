import { cp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const contentUi = hub => join(hub.feedback, '../ui');

test('the layout of the match screen draws both resolutions, the key table and the in-game captures', async ({ page, request, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), contentUi(hub), { recursive: true });
  await page.goto('/game/ui');
  await page.getByRole('link', { name: 'Layout of the match screen' }).click();
  await expect(page).toHaveURL(/\/game\/ui\/layout$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Layout of the match screen');
  await expect(page.getByRole('status')).toContainText('Approved by the owner (T543)');

  for (const [id, width, height] of [['1920x1080', 1920, 1080], ['1280x720', 1280, 720]]) {
    const wireframe = page.getByRole('group', { name: 'HUD at ' + id });
    await expect(wireframe).toHaveAttribute('viewBox', `0 0 ${width} ${height}`);
    await expect(wireframe.getByRole('link')).toHaveCount(15);
  }
  const big = page.getByRole('figure', { name: /1920x1080/ });
  await big.getByRole('link', { name: 'Orders' }).click();
  await expect(page).toHaveURL(/#region-command-grid$/);
  const grid = page.locator('#region-command-grid');
  await expect(grid).toBeFocused();
  await expect(grid.getByRole('row', { name: /1920x1080/ })).toContainText('1350, 868');
  await expect(grid.getByRole('row', { name: /1280x720/ })).toContainText('191 × 133');
  await expect(grid.getByRole('link', { name: /WBC2: Command buttons/ })).toHaveAttribute('href', '/reference/ui#screen-hud-hero');

  const selection = page.locator('#region-selection-panel');
  for (const state of ['Single unit', 'Group', 'Building', 'Mine']) {
    await expect(selection.getByRole('heading', { name: state, exact: true })).toBeVisible();
  }
  await expect(page.locator('#region-open-ground')).toContainText('No WBC2 region');

  const keys = page.getByRole('table', { name: 'Keys' });
  await expect(keys.getByRole('row')).toHaveCount(34);
  await expect(keys.getByRole('row', { name: /^Ctrl\+D/ })).toContainText('Destroy');
  await expect(keys.getByRole('row', { name: /^Tab/ })).toContainText('Next production building');
  await expect(keys).not.toContainText('F1-F9');

  const compare = page.getByRole('table', { name: 'Before T543, Now, WBC2 and AoE2' });
  await expect(compare.getByRole('row')).toHaveCount(16);

  const questions = page.getByRole('region', { name: 'Open questions' }).getByRole('listitem');
  await expect(questions).toHaveCount(2);
});

test('the layout page says so when the proposal file is missing', async ({ page, hub }) => {
  await rm(join(contentUi(hub), 'layout.json'), { force: true });
  await page.goto('/game/ui/layout');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Layout of the match screen');
  await expect(page.locator('main')).toContainText('No layout yet');
});

test('the layout page fits a 360 px screen without page-wide scrolling', async ({ page, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), contentUi(hub), { recursive: true });
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto('/game/ui/layout');
  await expect(page.getByRole('group', { name: 'HUD at 1920x1080' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
});
