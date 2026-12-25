import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true });

test('the main pages fit a phone: nothing sideways, big enough to touch', async ({ page }) => {
  for (const path of ['/', '/production/flow', '/production/art', '/production/art/rangers/scout', '/races', '/game/mechanics', '/game/effects', '/balance', '/production/tasks', '/production/feedback']) {
    await page.goto(path);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await page.waitForLoadState('networkidle');
    const found = await page.evaluate(() => ({
      sideways: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      small: [...document.querySelectorAll('main button, header button, .tab-bar a')]
        .filter(node => node.checkVisibility() && !node.closest('table') && node.getBoundingClientRect().height < 44).map(node => node.textContent.trim()),
      zooming: [...document.querySelectorAll('input, select, textarea')]
        .filter(node => node.checkVisibility() && parseFloat(getComputedStyle(node).fontSize) < 16).map(node => node.id || node.name),
      header: document.querySelector('header').getBoundingClientRect().height,
    }));
    expect(found, path).toMatchObject({ sideways: 0, small: [], zooming: [] });
    expect(found.header, path).toBeLessThan(70);
  }
});

test('the main places are one tap away and never cover the page', async ({ page }) => {
  await page.goto('/races');
  const tabs = page.getByRole('navigation', { name: 'Quick access' });
  await expect(tabs.getByRole('link')).toHaveText(['Flow', 'Art', 'Races', 'Tasks']);
  await expect(tabs.getByRole('link', { name: 'Races' })).toHaveAttribute('aria-current', 'page');
  await tabs.getByRole('link', { name: 'Art' }).tap();
  await expect(page).toHaveURL(/\/production\/art$/);
  await expect(page.getByRole('row', { name: /Scout/ })).toBeVisible();
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  const gap = await page.evaluate(() => document.querySelector('.tab-bar').getBoundingClientRect().top - document.querySelector('main').getBoundingClientRect().bottom);
  expect(gap).toBeGreaterThanOrEqual(0);
});

test('the Hub can be put on the home screen', async ({ page, request }) => {
  await page.goto('/');
  const manifest = await (await request.get(await page.locator('link[rel=manifest]').getAttribute('href'))).json();
  expect(manifest.start_url).toBe('/production/flow');
  for (const { src } of manifest.icons) expect((await request.get(src)).headers()['content-type']).toBe('image/png');
});
