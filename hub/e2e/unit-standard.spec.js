import { expect, test } from './hub-fixture.js';
import { newArt } from './art-helpers.js';

test('the standard lists its steps and what each unit in the game misses', async ({ page }) => {
  await page.goto('/production/unit-standard');
  await expect(page.getByRole('heading', { level: 1, name: 'Unit standard' })).toBeVisible();
  await expect(page.getByRole('navigation').getByRole('link', { name: 'Unit standard' })).toHaveAttribute('aria-current', 'page');
  const steps = page.getByRole('region', { name: 'Steps' }).getByRole('listitem');
  await expect(steps).toHaveCount(6);
  await expect(steps.nth(3)).toContainText('Bake, join and rig');
  const units = page.getByRole('region', { name: 'Units in the game' });
  await expect(units).toContainText('2 of 2 units are out of the standard');
  const archer = units.getByRole('article', { name: 'BP_ArcherUnit' });
  await expect(archer).toContainText('No low poly model: 25,227 triangles, the limit is 6,000.');
  await expect(archer).toContainText('Go back to: Light model');
  await expect(archer.getByRole('link', { name: 'Unit art' })).toHaveAttribute('href', '/production/art/rangers/archer');
  await expect(units.getByRole('article', { name: 'BP_ScoutUnit' })).toContainText('In the game without art in the Hub.');
});

test('Home and the art pages warn about units out of the standard', async ({ page }) => {
  await page.goto('/');
  const warning = page.getByRole('alert', { name: 'Units out of the standard' });
  await expect(warning).toContainText('2 units in the game are out of the standard');
  await expect(warning.getByRole('link')).toHaveAttribute('href', '/production/unit-standard');
  await page.goto('/production/art');
  await expect(page.getByRole('alert', { name: 'Units out of the standard' })).toBeVisible();
  await newArt(page, 'archer', 'Archer');
  await expect(page.getByRole('alert', { name: 'Units out of the standard' })).toContainText('Body and gear are not joined: 4 meshes');
  await newArt(page, 'warden', 'Warden');
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Warden');
  await expect(page.getByRole('alert', { name: 'Units out of the standard' })).toHaveCount(0);
});

test('a phone shows the page without sideways scrolling', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto('/production/unit-standard');
  await expect(page.getByRole('article', { name: 'BP_ArcherUnit' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});
