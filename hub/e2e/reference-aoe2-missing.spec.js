import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'reference-no-sounds' });

test('the AoE2 reference shows empty states without extracted data', async ({ page }) => {
  await page.goto('/reference/aoe2');
  await expect(page.getByRole('main').getByRole('status')).toContainText('AoE2 data is not extracted');
  await page.goto('/reference/aoe2/units');
  await expect(page.getByRole('main').getByRole('status')).toContainText('AoE2 data is not extracted');
  await expect(page.getByRole('table')).toHaveCount(0);

  await page.goto('/reference/aoe2/ui');
  await expect(page.getByRole('main').getByRole('status').first()).toContainText('AoE2 interface images are not extracted');
  await expect(page.locator('main img')).toHaveCount(0);
  const hud = page.getByRole('region', { name: 'In-game HUD, Town Center selected' });
  await expect(hud).toContainText('No image for this screen');
  await expect(hud.getByRole('row', { name: /Minimap/ }).first()).toContainText('3091, 1762');
  await expect(page.getByRole('region', { name: 'WBC2 and AoE2 side by side' }).getByRole('row', { name: /Commands/ })).toBeVisible();
});
