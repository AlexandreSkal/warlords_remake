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

test('Home shows moved destinations and tasks needing the owner on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  expect((await page.goto('/')).status()).toBe(200);
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'What moved' }).getByRole('link', { name: 'Races' }))
    .toHaveAttribute('href', '/races');
  await expect(main.getByRole('region', { name: 'Tasks needing the owner' }).getByRole('link', { name: /Approve the map/ })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Design status' }).getByRole('link', { name: 'Scout · missing: death' })).toBeVisible();
  await expect(main.getByRole('link', { name: '1 open decision' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});
