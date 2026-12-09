import { expect, test } from './hub-fixture.js';

test('unit records show an icon and manual match labels', async ({ page }) => {
  await page.goto('/reference');
  await page.getByRole('link', { name: 'Game unit records' }).click();
  const row = page.getByRole('row', { name: /Moss Sentinel/ });
  await expect(row.getByRole('cell', { name: 'Rangers', exact: true })).toBeVisible();
  await expect(row.getByRole('cell', { name: 'Matched', exact: true })).toBeVisible();
  const icon = row.locator('img');
  await expect(icon).toBeVisible();
  await expect.poll(() => icon.evaluate(img => img.naturalWidth)).toBeGreaterThan(0);
  await page.getByRole('checkbox', { name: 'Only unmatched' }).check();
  await expect(row).toHaveCount(0);
  await expect(page.getByRole('row', { name: /Meadow Strider/ }).getByRole('cell', { name: 'Neutral (animal)' })).toBeVisible();

  await page.goto('/reference');
  await page.getByRole('link', { name: 'Unmatched manual rows (1 of 2)' }).click();
  await expect(page.getByRole('link', { name: 'Dune Keeper' })).toBeVisible();
});

test('a reference record opens from the table', async ({ page }) => {
  await page.goto('/reference/units');
  const record = page.getByRole('link', { name: 'Moss Sentinel (URES)' });
  await expect(record).toBeVisible();
  await record.click();
  await expect(page).toHaveURL(/\/reference\/units\/0$/);
  await expect(page.getByRole('heading', { name: 'Moss Sentinel (URES)', level: 1 })).toBeVisible();
  await expect(page.getByText('Rangers', { exact: true })).toBeVisible();
});
