import { mkdir, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';
import { newArt } from './art-helpers.js';

test('the standard lists its steps and what each unit in the game misses', async ({ page }) => {
  await page.goto('/production/unit-standard');
  await expect(page.getByRole('heading', { level: 1, name: 'Art flow' })).toBeVisible();
  await expect(page.getByRole('navigation').getByRole('link', { name: 'Art flow' })).toHaveAttribute('aria-current', 'page');
  const steps = page.getByRole('region', { name: 'Art steps' }).getByRole('listitem');
  await expect(steps).toHaveCount(10);
  await expect(steps.nth(6)).toContainText('Bake, join and rig');
  const units = page.getByRole('region', { name: 'Units in the game' });
  await expect(units).toContainText('2 of 2 units are out of the standard');
  const archer = units.getByRole('article', { name: 'BP_ArcherUnit' });
  await expect(archer).toContainText('No low poly model: 25,227 triangles, the limit is 6,000.');
  await expect(archer).toContainText('Go back to: Light model');
  await expect(archer.getByRole('link', { name: 'Unit art' })).toHaveAttribute('href', '/production/art/rangers/archer');
  await expect(units.getByRole('article', { name: 'BP_ScoutUnit' })).toContainText('In the game without art in the Hub.');
});

test('the button checks the animations against the present balance speed', async ({ page, hub }) => {
  const units = join(hub.content, 'balance/units');
  await mkdir(units, { recursive: true });
  const speed = value => writeFile(join(units, 'archer.json'), JSON.stringify({ id: 'archer', stats: { speed: value } }));
  // Milliseconds a cell at Speed 0 to 4, as in content/mechanics/move-speed.json.
  const rows = [1200, 900, 800, 700, 600].map((ms, points) => [points, ms]);
  await mkdir(join(hub.content, 'mechanics'), { recursive: true });
  await writeFile(join(hub.content, 'mechanics/move-speed.json'), JSON.stringify({ id: 'move-speed', tables: [{ id: 'step', rows }] }));
  await speed(3);
  await page.goto('/production/unit-standard');
  const section = page.getByRole('region', { name: 'Animation and speed' });
  await expect(section).toContainText('Every unit has two ways to move');
  await section.getByRole('button', { name: 'Check animations' }).click();
  await expect(section).toContainText('1 of 1 units need new animations');
  const row = section.getByRole('row').filter({ hasText: 'BP_ArcherUnit' });
  await expect(row).toContainText('Run, plays at 1.59×');
  await expect(row).toContainText('Walk (120 cm/s): 0 to 0.3');
  await expect(row).toContainText('Make a clip near 286 cm/s.');
  await speed(2);
  await section.getByRole('button', { name: 'Check animations' }).click();
  await expect(section).toContainText('All 1 units fit');
  await expect(row).toContainText('Run, plays at 1.39×');
  await expect(row).toContainText('the balance speed 2 asks for 250');
  for (const folder of ['balance', 'mechanics']) await rm(join(hub.content, folder), { recursive: true });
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
