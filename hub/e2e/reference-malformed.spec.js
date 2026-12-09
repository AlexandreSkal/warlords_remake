import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'reference-malformed' });

test('unreadable merged units show only the data warning', async ({ page }) => {
  await page.goto('/reference/units');
  await expect(page.getByRole('status')).toContainText('Could not read units-merged.json');
  await expect(page.getByText('This file has no records yet.')).toHaveCount(0);
});
