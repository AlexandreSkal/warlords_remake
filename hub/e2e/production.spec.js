import { expect, test } from './hub-fixture.js';

test('the asset library shows model ownership and metadata at phone width', async ({ page, request }) => {
  const response = await request.get('/api/assets?race=rangers');
  expect(response.status()).toBe(200);
  const assets = await response.json();
  expect(assets).toEqual(expect.arrayContaining([
    expect.objectContaining({
      path: 'races/rangers/units/scout/preview.gltf', type: 'gltf',
      owner: { path: 'races/rangers/units/scout/unit.json', url: '/races/rangers/units/scout' },
      triangles: 2, clips: ['Patrol'], validation: 'valid',
    }),
    expect.objectContaining({ path: 'races/rangers/units/scout/thumbnail.png', type: 'png' }),
  ]));
  expect(assets.some(asset => asset.path.startsWith('neutral/'))).toBe(false);

  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production/assets?race=rangers');
  const library = page.getByRole('region', { name: 'Asset library' });
  const row = library.getByRole('row', { name: /preview\.gltf/ });
  await expect(row.getByRole('link', { name: 'scout' })).toHaveAttribute('href', '/races/rangers/units/scout');
  await expect(row.getByRole('cell', { name: 'Patrol' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('playtest notes can be opened and read at phone width', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production/playtests');
  const main = page.getByRole('main');
  await main.getByRole('link', { name: 'Border patrol' }).click();
  await expect(main.getByRole('heading', { level: 1, name: 'Border patrol' })).toBeVisible();
  await expect(main.getByRole('heading', { name: 'Observations' })).toBeVisible();
  await expect(main.getByRole('link', { name: 'scout-patrol' })).toHaveAttribute('href', '/design/decisions/scout-patrol');
  await expect(main.getByText('Scouts held the crossing')).toBeVisible();
  await expect(main.getByText('<img src=x onerror=alert(1)>', { exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('the task board announces a timed-out Update and disables both buttons during cooldown', async ({ page }) => {
  await page.route('**/api/update/status', route => route.fulfill({ json: {
    state: 'idle', retryAfter: new Date(Date.now() + 60000).toISOString(), lastResult: 'timeout',
    deferredCount: 2, logFile: 'update-fixture.log',
  } }));
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production');
  await expect(page).toHaveURL(/\/production\/tasks$/);
  const status = page.getByRole('region', { name: 'Update status' });
  await expect(status.getByRole('status')).toContainText('Last Update timed out.');
  await expect(status.getByRole('status')).toContainText('2 pending comments deferred.');
  await expect(status.getByText('update-fixture.log')).toBeVisible();
  await expect(status.getByRole('button', { name: 'Update' })).toBeDisabled();
  await expect(page.getByRole('banner').getByRole('button', { name: 'Update' })).toBeDisabled();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});
