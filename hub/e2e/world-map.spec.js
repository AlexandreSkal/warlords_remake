import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

async function expectNoOverflow(page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
}

test('a battle map lists its placed neutral objects', async ({ page }) => {
  await page.goto('/world/maps/crossing');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'River Crossing', level: 1 })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Neutral objects' }).getByRole('link', { name: 'Gold Mine' })).toBeVisible();
  await expectNoOverflow(page);
});

test('the conquest map links regions, their neighbors and their battle maps on a phone', async ({ page }) => {
  await page.goto('/world');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'World', level: 1 })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'World map', exact: true }).click();
  await expect(main.getByText('Control every region.', { exact: true })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'Riverlands', exact: true }).click();
  await expect(main.getByRole('heading', { name: 'Riverlands', level: 1 })).toBeVisible();
  await expect(main.getByRole('link', { name: 'North Hill' })).toHaveAttribute('href', '/world/hill');
  await expect(main.getByRole('link', { name: 'Rangers' })).toBeVisible();
  await expect(main.getByText('Gold: 5', { exact: true })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'River Crossing' }).click();
  await expect(main.getByRole('heading', { name: 'River Crossing', level: 1 })).toBeVisible();
});
