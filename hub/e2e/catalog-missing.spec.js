import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'absent-catalog' });
test('known race deep links explain how to rebuild an absent reference', async ({ page }) => {
  for (const suffix of ['', '/units', '/buildings', '/tech-tree']) {
    await page.goto('/races/minotaurs' + suffix);
    await expect(page.locator('main')).toContainText('extract_manuals.py');
    await expect(page.locator('main')).toContainText('build_icons.py');
  }
  await page.goto('/races/unknown/tech-tree');
  await expect(page.locator('h1')).toHaveText('Page not found');
});

test('design races show rebuild instructions alongside their tech tree', async ({ page }) => {
  await page.goto('/races/rangers/tech-tree');
  await expect(page.locator('h1')).toHaveText('Rangers tech tree');
  await expect(page.locator('main')).toContainText('Tech tree by tier');
  await expect(page.locator('main')).toContainText('build_icons.py');
});
