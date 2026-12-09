import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'reference-no-sounds' });

test('a building without a catalog shows the build instruction', async ({ page }) => {
  await page.goto('/reference/buildings/0');
  await expect(page.getByRole('region', { name: 'Sounds' }).getByRole('status'))
    .toHaveText('Sound catalog not built (run build_sounds.py)');
});
