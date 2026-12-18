import { expect, test } from './hub-fixture.js';

test('the UI reference shows extracted screenshots with labelled regions and the hot keys', async ({ page, request }) => {
  await page.goto('/reference');
  await page.getByRole('link', { name: 'User interface' }).click();
  await expect(page).toHaveURL(/\/reference\/ui$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('WBC2 user interface');
  await expect(page.getByRole('navigation', { name: 'Breadcrumb' })).toContainText('Reference: WBC2');

  const hero = page.getByRole('region', { name: 'In-game HUD, hero selected' });
  const image = hero.getByRole('img', { name: 'In-game HUD, hero selected' });
  await expect(image).toHaveAttribute('src', '/reference-assets/ui/hud-hero.png');
  expect(await image.evaluate(node => node.complete && node.naturalWidth)).toBe(32);
  await expect(hero.locator('.ui-region')).toHaveCount(11);
  const minimap = hero.getByRole('row', { name: /Minimap/ });
  await expect(minimap).toContainText('132, 624');
  await expect(minimap).toContainText('128 × 128');

  const group = page.getByRole('region', { name: 'In-game HUD, group of units selected' });
  await expect(group.getByRole('img')).toHaveCount(0);
  await expect(group).toContainText('No image for this screen');
  await expect(group.getByRole('row', { name: /Group portraits/ })).toBeVisible();

  const keys = page.getByRole('region', { name: 'Hot keys' });
  await expect(keys.getByRole('table', { name: 'Hero' }).getByRole('row', { name: /spellbook/ })).toContainText('S');

  await page.getByRole('navigation', { name: 'Screens' }).getByRole('link', { name: 'Minimap' }).click();
  await expect(page).toHaveURL(/#screen-minimap$/);

  for (const path of ['/reference-assets/ui/missing.png', '/reference-assets/ui/hotkeys.json',
    '/reference-assets/ui/%2e%2e/units.json', '/reference-assets/ui/sprites/../hud-hero.png.png']) {
    expect((await request.get(path)).status(), path).toBe(404);
  }
});
