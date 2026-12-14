import { expect, test } from './hub-fixture.js';

test('the search index links fixture records to their canonical pages', async ({ request }) => {
  const response = await request.get('/api/search-index');
  expect(response.status()).toBe(200);
  const entries = await response.json();
  expect(entries).toEqual(expect.arrayContaining([
    { type: 'Units', title: 'Sentinel', url: '/races/rangers/units/sentinel' },
    { type: 'Reference', title: 'Moss Sentinel (URES)', url: '/reference/units/URES' },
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
  const main = page.getByRole('main');
  const top = (await main.boundingBox()).y;
  await page.keyboard.type('zzzz');
  await expect(search.getByRole('status')).toHaveText('No results');
  expect((await main.boundingBox()).y).toBe(top);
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
  await expect(reference).toHaveCSS('outline-style', 'solid');
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL('/reference/units/URES');
  await expect(page.getByRole('heading', { name: 'Moss Sentinel (URES)', exact: true })).toBeVisible();
});

test('search announces loading and an index error without opening results', async ({ page }) => {
  let failRequest;
  const pending = new Promise(resolve => { failRequest = resolve; });
  await page.route('**/api/search-index', async route => {
    await pending;
    await route.fulfill({ status: 500 });
  });
  await page.goto('/production/tasks');
  const search = page.getByRole('search', { name: 'Hub search' });
  const input = search.getByRole('combobox', { name: 'Search the Hub' });
  await input.fill('sentinel');
  try {
    await expect(search.getByRole('status')).toHaveText('Loading...');
  } finally {
    failRequest();
  }
  await expect(search.getByRole('status')).toHaveText('Could not load search results.');
  await expect(input).toHaveAttribute('aria-expanded', 'false');
});

test('slash stays in another field and Escape closes search results', async ({ page }) => {
  await page.goto('/reference/units');
  const filter = page.getByRole('searchbox', { name: 'Filter records' });
  await filter.press('/');
  await expect(filter).toHaveValue('/');
  await expect(filter).toBeFocused();
  const input = page.getByRole('combobox', { name: 'Search the Hub' });
  await expect(input).toHaveAttribute('aria-expanded', 'false');

  await input.fill('sentinel');
  const results = page.getByRole('listbox', { name: 'Search results' });
  await expect(results).toBeVisible();
  await input.press('ArrowDown');
  await input.press('Escape');
  await expect(results).toBeHidden();
  await expect(input).toHaveAttribute('aria-expanded', 'false');
  await expect(input).not.toHaveAttribute('aria-activedescendant', /.+/);
  await expect(input).toBeFocused();
});

test('search ranks and limits results within ordered groups', async ({ page }) => {
  await page.route('**/api/search-index', route => route.fulfill({ json: [
    { type: 'Reference', title: 'Scout', url: '/reference/units/SCOT' },
    { type: 'Units', title: 'Night Scout', url: '/unit/night-scout' },
    { type: 'Units', title: 'Scout Captain', url: '/unit/scout-captain' },
    { type: 'Units', title: 'Scout', url: '/unit/scout' },
    ...Array.from({ length: 7 }, (_, i) => ({ type: 'Units', title: 'Scout ' + i, url: '/unit/scout-' + i })),
    { type: 'Guide', title: 'Scout tactics', url: '/guide/scout' },
    { type: 'Tasks', title: 'T123 · Scout balance', url: '/production/tasks/T123' },
  ] }));
  await page.goto('/production/tasks');
  await page.getByRole('combobox', { name: 'Search the Hub' }).fill('scout');
  const groups = page.getByRole('listbox', { name: 'Search results' }).getByRole('group');
  for (const [position, name] of ['Units', 'Guide', 'Tasks', 'Reference'].entries()) {
    await expect(groups.nth(position)).toHaveAccessibleName(name);
  }
  const units = page.getByRole('group', { name: 'Units' }).getByRole('option');
  await expect(units).toHaveCount(8);
  await expect(units.nth(0)).toHaveText('Scout');
  await expect(units.nth(1)).toHaveText('Scout Captain');
  await expect(page.getByRole('group', { name: 'Units' }).getByText('2 more', { exact: true })).toBeVisible();
});
