import { expect, test } from './hub-fixture.js';

test('the main menu opens every Hub section', async ({ page }) => {
  await page.goto('/');
  const menu = page.getByRole('navigation', { name: 'Main navigation' });
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Warlords Hub' })).toBeVisible();

  for (const name of ['Races', 'Balance', 'Mechanics', 'Mechanics map', 'Attributes', 'UI', 'World', 'Tasks', 'Feedback inbox', 'Playtests', 'Assets', 'Design guide', 'Reference: WBC2', 'Reference: AoE2']) {
    const link = menu.getByRole('link', { name, exact: true });
    await link.click();
    await expect(main.getByRole('heading', { name, exact: true, level: 1 })).toBeVisible();
    await expect(link).toHaveAttribute('aria-current', 'page');
  }
});

test('tree remembers collapsed branches and reveals the current route', async ({page}) => {
  await page.goto('/');
  const nav = page.locator('#hub-nav');
  const game = nav.getByRole('button', {name:'Game', exact:true});
  const size = locator => locator.evaluate(node => parseFloat(getComputedStyle(node).fontSize));
  await expect(game).toBeVisible();
  expect(await size(game)).toBeGreaterThan(await size(nav.getByRole('link', {name:'Mechanics', exact:true})));
  await expect(nav.getByText('3D Models')).toHaveCount(0);
  const studio = nav.locator('section[data-label="Studio"]');
  await expect(studio.getByRole('link', {name:'Mechanics'})).toHaveCount(0);
  const gameSection = nav.locator('section[data-label="Game"]');
  for (const name of ['Races', 'Balance', 'Mechanics', 'Attributes']) {
    await expect(gameSection.getByRole('link', {name, exact:true})).toHaveCount(1);
  }
  expect(await size(nav.getByRole('button',{name:'Studio'}))).toBeGreaterThan(await size(nav.getByText('Tasks',{exact:false}).first()));
  await expect(nav.locator('a').filter({hasText:/Vision|Decisions|Heroes|Magic/})).toHaveCount(0);
  await expect(page.locator('[aria-labelledby="what-moved"] a[href="/design/vision"]')).toHaveCount(0);
  await nav.getByText('Collapse all').click();
  await page.reload();
  await expect(game).toHaveAttribute('aria-expanded','false');
  await expect(nav.locator('a:visible')).toHaveText(['Home']);
  await game.press('Enter');
  await expect(game).toHaveAttribute('aria-expanded','true');
  await game.press('Space');
  await expect(game).toHaveAttribute('aria-expanded','false');
  await page.goto('/races/minotaurs/units');
  await expect(nav.locator('[aria-current]')).toHaveText('Units');
  await expect(nav.locator('[aria-current]')).toBeVisible();
  await expect(page.locator('.breadcrumb li')).toHaveText(['Home','Game','Races','Minotaurs','Units']);
  await page.setViewportSize({width:375,height:700});
  await page.locator('#menu-toggle').click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
  await page.goto('/design/vision');
  await expect(page.locator('h1')).toHaveText('Vision');
});

test('reference-only tech trees have an empty state and unknown races stay missing', async ({ page }) => {
  await page.goto('/races/minotaurs/tech-tree');
  await expect(page.locator('h1')).toHaveText('Minotaurs tech tree');
  await page.goto('/races/unknown/tech-tree');
  await expect(page.locator('h1')).toHaveText('Page not found');
});

test('detail breadcrumbs preserve the race display name', async ({ page }) => {
  await page.route('**/api/navigation', async route => {
    const response = await route.fetch();
    const json = await response.json();
    json.races.find(race => race.id === 'rangers').name = 'Frontier Rangers';
    await route.fulfill({ response, json });
  });
  await page.goto('/races/rangers/units/scout');
  await expect(page.locator('.breadcrumb a[href="/races/rangers"]')).toHaveText('Frontier Rangers');
});
