import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

test('the v2 unit and model pages show their comment controls on a phone', async ({ page }) => {
  const main = page.getByRole('main');
  await page.goto('/design/races/rangers/scout');
  await expect(main.getByRole('heading', { level: 1, name: 'Scout' })).toBeVisible();
  await expect(main.getByRole('heading', { name: 'Stats' })).toBeVisible();
  await expect(main.getByRole('term')).toHaveText(['hits', 'armor.fire']);
  await expect(main.getByRole('button', { name: 'Comment on Scout stats.hits', exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);

  await page.goto('/models/rangers/scout');
  await expect(main.getByRole('heading', { level: 1, name: 'Scout' })).toBeVisible();
  await expect(main.getByRole('button', { name: 'Comment on Scout model', exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('a v2 world shows regions and counts comments on the region description', async ({ page, request }) => {
  const saved = await request.post('/api/feedback', {
    data: { target: { path: 'world/world.json', field: 'regions.0.description' }, text: 'Describe the river crossing.' },
  });
  expect(saved.ok()).toBe(true);
  await page.goto('/levels/frontier');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { level: 1, name: 'Frontier' })).toBeVisible();
  const regions = main.getByRole('list', { name: 'Regions' });
  const riverlands = regions.getByRole('listitem').filter({
    has: page.getByRole('heading', { name: 'Riverlands', exact: true }),
  });
  await expect(riverlands.getByRole('button', { name: 'Comment on Riverlands', exact: true })).toBeVisible();
  await expect(riverlands.getByRole('heading', { name: 'Description', exact: true })).toBeVisible();
  await expect(riverlands.getByRole('link', { name: 'River Crossing', exact: true })).toBeVisible();
  await expect(riverlands.getByRole('button', { name: 'Comment on Riverlands map', exact: true })).toBeVisible();
  await expect(regions.getByRole('heading', { name: 'North Hill', exact: true })).toBeVisible();
  await expect(regions.getByRole('link', { name: 'Hill Pass', exact: true })).toBeVisible();
  const description = riverlands.getByRole('button', { name: 'Comment on Riverlands description', exact: true });
  await expect(description).toHaveText('Comment (1)');
  await description.click();
  await expect(page.getByRole('dialog', { name: 'Feedback' }).getByText('Describe the river crossing.')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('comment history shows moved targets and excludes unresolved legacy targets', async ({ page }) => {
  const path = 'races/rangers/units/scout/unit.json';
  const legacyPath = 'units/rangers/scout.json';
  const record = { status: 'pending', createdAt: '2026-12-09T00:00:00Z' };
  await page.route('**/api/feedback', route => route.fulfill({ json: [
    { ...record, text: 'Moved scout comment.', target: {
      path, field: 'stats.hits', legacy: { path: legacyPath, field: 'stats.hits' },
    } },
    { ...record, text: 'Legacy scout comment needs review.', target: {
      path: legacyPath, field: 'stats.hits', legacy: { path: legacyPath, field: 'stats.hits' }, unresolved: true,
    } },
    { ...record, text: 'A comment on another field.', target: {
      path: legacyPath, field: 'role', legacy: { path, field: 'role' },
    } },
  ] }));
  await page.goto('/design/races/rangers/scout');
  const hits = page.getByRole('main').getByRole('button', { name: 'Comment on Scout stats.hits', exact: true });
  await expect(hits).toHaveText('Comment (1)');
  await hits.click();
  const history = page.getByRole('dialog', { name: 'Feedback' });
  await expect(history.getByText('Moved scout comment.', { exact: true })).toBeVisible();
  await expect(history.getByText('moved from ' + legacyPath, { exact: true })).toBeVisible();
  await expect(history.getByText('Legacy scout comment needs review.', { exact: true })).toHaveCount(0);
});
