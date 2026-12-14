import { expect, test } from './hub-fixture.js';

test('the search index links fixture records to their canonical pages', async ({ request }) => {
  const response = await request.get('/api/search-index');
  expect(response.status()).toBe(200);
  const entries = await response.json();
  expect(entries).toEqual(expect.arrayContaining([
    { type: 'Units', title: 'Sentinel', url: '/races/rangers/units/sentinel' },
    { type: 'Reference', title: 'Moss Sentinel', url: '/reference/units/URES' },
    { type: 'Guide', title: 'Combat positioning', url: '/guide/combat-positioning' },
    { type: 'Tasks', title: 'T101 · Define patrol routes', url: '/production/tasks/T101' },
  ]));
});

test('search works by keyboard and fits the phone viewport', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production/tasks');
  await expect(page.getByRole('heading', { name: 'Tasks', exact: true })).toBeVisible();
  await page.keyboard.press('/');
  const search = page.getByRole('search', { name: 'Hub search' });
  const input = search.getByRole('combobox', { name: 'Search the Hub' });
  await expect(input).toBeFocused();
  await page.keyboard.type('zzzz');
  await expect(search.getByRole('status')).toHaveText('No results');
  await page.keyboard.press('Control+a');
  await page.keyboard.type('sentinel');
  const results = search.getByRole('listbox', { name: 'Search results' });
  await expect(results.getByRole('group', { name: 'Units' }).getByRole('option', { name: 'Sentinel', exact: true })).toBeVisible();
  const reference = results.getByRole('group', { name: 'Reference' }).getByRole('option', { name: 'Moss Sentinel' });
  await expect(reference).toBeVisible();
  const { scrollWidth, clientWidth } = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
  }));
  expect(scrollWidth).toBeLessThanOrEqual(clientWidth);
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  await expect(reference).toHaveAttribute('aria-selected', 'true');
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL('/reference/units/URES');
  await expect(page.getByRole('heading', { name: 'Moss Sentinel (URES)', exact: true })).toBeVisible();
});
