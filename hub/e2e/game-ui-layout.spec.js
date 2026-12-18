import { cp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const contentUi = hub => join(hub.feedback, '../ui');

test('the layout proposal draws both resolutions and links each region to WBC2 and AoE2', async ({ page, request, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), contentUi(hub), { recursive: true });
  await page.goto('/game/ui');
  await page.getByRole('link', { name: 'Layout proposal' }).click();
  await expect(page).toHaveURL(/\/game\/ui\/layout$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('UI layout proposal');
  await expect(page.getByRole('status')).toContainText('waiting for owner approval');

  for (const [id, width, height] of [['1920x1080', 1920, 1080], ['1280x720', 1280, 720]]) {
    const wireframe = page.getByRole('group', { name: 'Proposed HUD at ' + id });
    await expect(wireframe).toHaveAttribute('viewBox', `0 0 ${width} ${height}`);
    await expect(wireframe.getByRole('link')).toHaveCount(13);
  }
  const big = page.getByRole('figure', { name: /1920x1080/ });
  await big.getByRole('link', { name: 'Command grid' }).click();
  await expect(page).toHaveURL(/#region-command-grid$/);
  const grid = page.locator('#region-command-grid');
  await expect(grid).toBeFocused();
  await expect(grid.getByRole('row', { name: /1920x1080/ })).toContainText('1472, 848');
  await expect(grid.getByRole('row', { name: /1280x720/ })).toContainText('292 × 160');
  await expect(grid.getByRole('listitem').filter({ has: page.locator('kbd', { hasText: /^Tab$/ }) })).toContainText('next page');
  await expect(grid.getByRole('link', { name: /WBC2: Command buttons/ })).toHaveAttribute('href', '/reference/ui#screen-hud-hero');
  await expect(grid.getByRole('link', { name: /AoE2: Command grid/ })).toHaveAttribute('href', '/reference/aoe2/ui#screen-hud');

  const selection = page.locator('#region-selection-panel');
  for (const state of ['Single unit', 'Group of one type', 'Building', 'Mixed group']) {
    await expect(selection.getByRole('heading', { name: state })).toBeVisible();
  }
  await expect(page.locator('#region-control-groups')).toContainText('No WBC2 region');

  const compare = page.getByRole('table', { name: 'Current Warlords, proposal, WBC2 and AoE2' });
  await expect(compare.getByRole('row')).toHaveCount(14);
  await expect(compare.getByRole('row', { name: /Minimap/ })).toContainText('overlapping');

  const current = page.getByRole('region', { name: 'Current game' });
  await expect(current.getByRole('img', { name: /Current game: two units selected/ })).toBeVisible();
  expect(await current.getByRole('img', { name: /two units selected/ }).evaluate(node => node.naturalWidth)).toBe(960);
  await expect(current.getByRole('img', { name: 'Current HUD at 960x540' }).locator('rect')).toHaveCount(8);

  const questions = page.getByRole('region', { name: 'Open questions' }).getByRole('listitem');
  await expect(questions).toHaveCount(10);
  await expect(questions.first()).toContainText('Recommended:');

  for (const path of ['/ui-assets/layout.json', '/ui-assets/../layout.json', '/ui-assets/missing.png']) {
    expect((await request.get(path)).status(), path).toBe(404);
  }
});

test('the layout page says so when the proposal file is missing', async ({ page, hub }) => {
  await rm(join(contentUi(hub), 'layout.json'), { force: true });
  await page.goto('/game/ui/layout');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('UI layout proposal');
  await expect(page.locator('main')).toContainText('No layout proposal yet');
});

test('the layout page fits a 360 px screen without page-wide scrolling', async ({ page, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), contentUi(hub), { recursive: true });
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto('/game/ui/layout');
  await expect(page.getByRole('group', { name: 'Proposed HUD at 1920x1080' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
});
