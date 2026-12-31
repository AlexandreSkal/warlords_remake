import { expect, test } from './hub-fixture.js';

test('the phone menu opens and identifies the Tasks destination', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  expect((await page.goto('/production/tasks')).status()).toBe(200);
  const menu = page.getByRole('button', { name: 'Menu', exact: true });
  const nav = page.getByRole('navigation', { name: 'Main navigation' });
  await expect(menu).toHaveAttribute('aria-expanded', 'false');
  await expect(nav).toBeHidden();
  await menu.click();
  await expect(menu).toHaveAttribute('aria-expanded', 'true');
  await expect(nav.getByRole('link', { name: 'Tasks', exact: true })).toHaveAttribute('aria-current', 'page');
  await menu.click();
  await expect(menu).toHaveAttribute('aria-expanded', 'false');
});

test('old section URLs redirect with 307 and preserve the query', async ({ request }) => {
  for (const [oldUrl, destination] of [
    ['/design', '/design/vision'],
    ['/design/races/', '/races'],
    ['/design/races/rangers', '/races/rangers'],
    ['/design/races/rangers/scout', '/races/rangers/units/scout'],
    ['/levels', '/world'],
    ['/levels/frontier', '/world/frontier'],
    ['/models', '/production/assets'],
    ['/models/rangers', '/production/assets?race=rangers'],
    ['/models/rangers/scout', '/races/rangers/units/scout#model'],
    ['/tasks', '/production/tasks'],
    ['/tasks/T101', '/production/tasks/T101'],
    ['/knowledge', '/guide'],
    ['/knowledge/patrol-rules', '/guide/patrol-rules'],
    ['/production', '/production/tasks'],
    ['/reference/units/0', '/reference/units/URES'],
  ]) {
    const response = await request.get(oldUrl, { maxRedirects: 0 });
    expect(response.status(), oldUrl).toBe(307);
    expect(response.headers().location, oldUrl).toBe(destination);
  }
  const query = await request.get('/models/rangers?sort=name', { maxRedirects: 0 });
  expect(query.headers().location).toBe('/production/assets?sort=name&race=rangers');
});

test('Home shows the four dashboard sections on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/');
  const main = page.getByRole('main');
  const region = name => main.getByRole('region', { name });
  await expect(region('Needs you').getByRole('link', { name: /Approve the map/ })).toBeVisible();
  expect(await main.locator('section').first().getAttribute('aria-label')).toBe('Game at a glance');
  await expect(region('Recently done').getByRole('link', { name: /Completed patrols/ })).toHaveAttribute('href', '/production/tasks/T104');
  await expect(region('Next up')).toContainText('Tune patrol speed');
  await expect(region('Game at a glance').getByRole('link')).toHaveCount(3);
  await expect(main).not.toContainText('What moved');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('Home hides empty owner requests and successful validation', async ({page}) => {
  await page.route('**/api/home', route => route.fulfill({json:{owner:[],recent:[],next:[]}}));
  await page.route('**/api/feedback', route => route.fulfill({json:[]}));
  await page.route('**/api/validate', route => route.fulfill({json:{errors:[]}}));
  await page.goto('/');
  await expect(page.getByRole('region',{name:'Next up'})).toBeVisible();
  await expect(page.getByRole('region',{name:'Needs you'})).toHaveCount(0);
  await expect(page.locator('main a[href="/api/validate"]')).toHaveCount(0);
});

test('Home pages the newest owner tasks and links to the full board', async ({ page }) => {
  const owner = [8, 12, 9, 10, 11, 13].map(n => ({ id: 'T' + n, title: 'Review' }));
  await page.route('**/api/home', route => route.fulfill({ json: { owner, recent: [], next: [] } }));
  await page.goto('/');
  const panel = page.getByRole('region', { name: 'Needs you' });
  const tasks = panel.getByRole('link', { name: /Review/ });
  await expect(tasks).toHaveCount(5, { timeout: 1500 });
  await expect(tasks.first()).toContainText('T13');
  await panel.getByRole('button', { name: 'Next' }).click();
  await expect(tasks).toHaveText(['T8 · Review']);
  await panel.getByRole('button', { name: 'Previous' }).click();
  await expect(tasks).toHaveCount(5);
  await panel.getByRole('link', { name: 'All tasks' }).click();
  await expect(page).toHaveURL(/\/production\/tasks$/);
});
