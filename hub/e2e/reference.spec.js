import { expect, test } from './hub-fixture.js';

test('unit records show an icon and manual match labels', async ({ page }) => {
  await page.goto('/reference');
  await page.getByRole('link', { name: 'Game unit records' }).click();
  const row = page.getByRole('row', { name: /Moss Sentinel/ });
  await expect(row.getByRole('cell', { name: 'Rangers', exact: true })).toBeVisible();
  await expect(row.getByRole('cell', { name: 'Matched', exact: true })).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'File', exact: true })).toHaveCount(0);
  await expect(row.getByRole('cell', { name: 'sentinel.arm, sentinel-alt.arm' })).toBeVisible();
  const icon = row.locator('img');
  await expect(icon).toBeVisible();
  await expect.poll(() => icon.evaluate(img => img.naturalWidth)).toBeGreaterThan(0);
  await page.getByRole('checkbox', { name: 'Only units without a manual row' }).check();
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
  await expect(page.getByRole('heading', { name: 'Rangers', exact: true })).toBeVisible();
  await expect(page.getByText('Manual match: Matched', { exact: true })).toBeVisible();
  await expect(page.getByText('sentinel.arm, sentinel-alt.arm', { exact: true })).toBeVisible();
});

test('a matched manual row still opens, links to its unit, and accepts feedback', async ({ page }) => {
  await page.goto('/reference/manual/0');
  await expect(page.getByRole('heading', { name: 'Moss Sentinel', level: 1 })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Moss Sentinel (URES)' })).toHaveAttribute('href', '/reference/units/0');
  await page.getByRole('button', { name: 'Comment on Moss Sentinel', exact: true }).click();
  await page.getByLabel('Comment', { exact: true }).fill('Review the manual row.');
  await page.getByRole('button', { name: 'Save comment' }).click();
  await expect(page.getByText('Comment saved.', { exact: true })).toBeVisible();
});

test('the reference filter finds shared units by faction', async ({ page }) => {
  await page.goto('/reference/units');
  await page.getByRole('searchbox', { name: 'Filter records' }).fill('Dwarves');
  await expect(page.getByRole('row', { name: /Ballista/ })
    .getByRole('cell', { name: 'Shared (siege/naval): Humans, Dwarves' })).toBeVisible();
  await expect(page.getByRole('row', { name: /Moss Sentinel/ })).toHaveCount(0);
});

test('the comparison picker links matched manual groups to their original rows', async ({ page }) => {
  await page.goto('/design/races/rangers/scout');
  await page.getByRole('button', { name: 'Choose a reference unit' }).click();
  await page.getByRole('combobox', { name: 'Reference unit' })
    .selectOption({ label: 'Moss Sentinel ? Rangers ? Manual' });
  await expect(page.getByRole('link', { name: 'Open reference record' })).toHaveAttribute('href', '/reference/manual/0');
});

test('unreadable merged units show a warning on the reference page', async ({ page }) => {
  await page.route('**/api/reference/units', route => route.fulfill({
    json: { rows: [], warning: 'Could not read units-merged.json: invalid unit data.' },
  }));
  await page.goto('/reference/units');
  await expect(page.getByRole('status')).toContainText('Could not read units-merged.json');
});
