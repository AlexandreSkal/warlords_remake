import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'reference-no-sounds' });

test('the UI reference keeps the regions and shows an empty state', async ({ page }) => {
  await page.goto('/reference/ui');
  await expect(page.getByRole('status')).toContainText('WBC2 interface images are not extracted');
  await expect(page.locator('main img')).toHaveCount(0);
  const building = page.getByRole('region', { name: 'In-game HUD, building selected' });
  await expect(building).toContainText('No image for this screen');
  await expect(building.getByRole('row', { name: /Selected picture/ })).toContainText('916, 624');
  await expect(page.getByRole('region', { name: 'Hot keys' })).toContainText('Hot keys are not extracted');
});
