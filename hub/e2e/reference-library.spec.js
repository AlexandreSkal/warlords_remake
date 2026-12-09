import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

async function fitsPhone(page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
    await page.evaluate(() => document.documentElement.clientWidth));
}

test('the library links directly to stable records and handles old URLs', async ({ page, request }) => {
  await page.goto('/reference/units');
  await expect(page.getByRole('link', { name: 'Moss Sentinel (URES)' })).toHaveAttribute('href', '/reference/units/URES');
  await fitsPhone(page);
  const redirect = await request.get('/reference/units/0?from=old', { maxRedirects: 0 });
  expect(redirect.status()).toBe(307);
  expect(redirect.headers().location).toBe('/reference/units/URES?from=old');
  await page.goto('/reference/units/999');
  await expect(page.getByRole('heading', { name: 'This record moved' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Search Game unit records' })).toHaveAttribute('href', '/reference/units');
  await fitsPhone(page);
});

test('the WBC2 library renders tech-tree tiers and nested combat rules', async ({ page }) => {
  await page.goto('/reference');
  await page.getByRole('link', { name: 'Tech tree', exact: true }).click();
  const rangers = page.getByRole('region', { name: 'Rangers' });
  await expect(rangers.getByRole('row', { name: 'Crystal Mine BRC1 1' })).toBeVisible();
  await fitsPhone(page);
  await page.goto('/reference');
  await page.getByRole('link', { name: 'Combat', exact: true }).click();
  await expect(page.getByRole('region', { name: 'Rules' }).getByText('Damage scales with armor.')).toBeVisible();
  await expect(page.getByRole('region', { name: 'Tables' }).getByText('Armor percent')).toBeVisible();
  await expect(page.getByRole('region', { name: 'Examples' }).getByText('21')).toBeVisible();
  await fitsPhone(page);
});
