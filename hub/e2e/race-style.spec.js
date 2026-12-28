import { expect, test } from './hub-fixture.js';
import { newArt, send } from './art-helpers.js';

test('the race page shows the art style and the approved units as references', async ({ page }) => {
  await page.goto('/races/rangers');
  const panel = page.getByRole('region', { name: 'Art style' });
  await expect(panel).toContainText('Quiet forest people');
  await expect(panel).toContainText('1.75 m');
  await expect(panel).toContainText('#4A6B3A');
  await expect(panel).toContainText('Bright metal.');
  await expect(panel).toContainText('Long and thin.');
  await expect(panel.getByRole('link', { name: 'An old film' })).toHaveAttribute('href', 'https://example.com/film');
  await expect(panel).toContainText('No approved unit yet');

  await newArt(page, 'style-a', 'Style A');
  await send(page, 'style-a', 'concept/character');
  await page.goto('/races/rangers');
  await expect(panel).toContainText('No approved unit yet');
  await page.evaluate(() => fetch('/api/art/rangers/style-a/concept/character/approve', { method: 'POST',
    headers: { 'Content-Type': 'application/json' }, body: '{"version":"v001"}' }));
  await page.reload();
  await expect(panel.getByRole('link', { name: 'Style A', exact: true })).toHaveAttribute('href', '/production/art/rangers/style-a');
  await expect(panel.getByRole('img')).toHaveCount(1);

  await page.goto('/production/art/rangers/style-a');
  await page.getByRole('link', { name: 'Art style of the race' }).click();
  await expect(page).toHaveURL(/\/races\/rangers$/);
});

test('the Units page links to the style, and a race without one shows no panel', async ({ page }) => {
  await page.goto('/races/rangers/units');
  await expect(page.getByRole('link', { name: 'Art style of the race' })).toHaveAttribute('href', '/races/rangers');
  await page.goto('/races/minotaurs');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect(page.getByRole('region', { name: 'Art style' })).toHaveCount(0);
});
