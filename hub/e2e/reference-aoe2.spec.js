import { expect, test } from './hub-fixture.js';

test('the AoE2 reference lists units with class and age filters and opens a unit', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('link', { name: 'Reference: AoE2' }).click();
  await expect(page).toHaveURL(/\/reference\/aoe2$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Reference: AoE2');
  await expect(page.getByRole('main')).toContainText('26272505');
  for (const name of ['Units', 'Buildings', 'Technologies', 'Civilisations', 'User interface']) {
    await expect(page.getByRole('main').getByRole('link', { name: new RegExp('^' + name) })).toBeVisible();
  }

  await page.getByRole('main').getByRole('link', { name: /^Units/ }).click();
  await expect(page).toHaveURL(/\/reference\/aoe2\/units$/);
  const table = page.getByRole('table', { name: 'AoE2 units' });
  await expect(table.getByRole('row')).toHaveCount(4);
  await expect(page.getByRole('status')).toHaveText('3 of 3 units');
  const archer = table.getByRole('row', { name: /Archer/ });
  await expect(archer).toContainText('Feudal Age');
  await expect(archer).toContainText('Archery Range');
  await expect(archer).toContainText('25 wood, 45 gold');
  await expect.poll(() => archer.locator('img').evaluate(node => node.complete && node.naturalWidth)).toBe(8);

  await page.getByLabel('Class').selectOption('Cavalry');
  await expect(table.getByRole('row')).toHaveCount(2);
  await expect(table).toContainText('Knight');
  await page.getByLabel('Class').selectOption('');
  await page.getByLabel('Age').selectOption('Feudal Age');
  await expect(page.getByRole('status')).toHaveText('1 of 3 units');
  await page.getByLabel('Age').selectOption('none');
  await expect(table).toContainText('Campaign Hero');
  await page.getByLabel('Age').selectOption('');
  await page.getByLabel('Civilisation').selectOption('Britons');
  await expect(page.getByRole('status')).toHaveText('1 of 3 units');
  await page.getByLabel('Civilisation').selectOption('');
  await page.getByRole('searchbox', { name: 'Filter units' }).fill('kni');
  await expect(page.getByRole('status')).toHaveText('1 of 3 units');
  await page.getByRole('searchbox', { name: 'Filter units' }).fill('');

  await table.getByRole('link', { name: 'Archer' }).click();
  await expect(page).toHaveURL(/\/reference\/aoe2\/units\/4$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Archer');
  await expect(page.getByRole('navigation', { name: 'Breadcrumb' })).toContainText('Reference: AoE2');
  await expect(page.getByRole('main').getByRole('link', { name: 'AoE2 units' })).toBeVisible();
  await expect(page.getByRole('table', { name: 'Attacks' }).getByRole('row', { name: /Base Pierce/ })).toContainText('4');
  await expect(page.getByRole('main')).toContainText('All-purpose Foot Archer.');
  await page.goto('/reference/aoe2/units/99999');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Page not found');
});

test('AoE2 buildings, technologies and civilisations render their rows', async ({ page }) => {
  await page.goto('/reference/aoe2/buildings');
  await expect(page.getByRole('table', { name: 'AoE2 buildings' }).getByRole('row', { name: /Archery Range/ })).toContainText('175 wood');
  await page.goto('/reference/aoe2/techs');
  const thumb = page.getByRole('table', { name: 'AoE2 technologies' }).getByRole('row', { name: /Thumb Ring/ });
  await expect(thumb).toContainText('Castle Age');
  await expect(thumb).toContainText('Archery Range');
  await page.goto('/reference/aoe2/civs');
  const britons = page.getByRole('table', { name: 'AoE2 civilisations' }).getByRole('row', { name: /Britons/ });
  await expect(britons).toContainText('Longbowman');
  await britons.getByRole('link', { name: 'Britons' }).click();
  await expect(page).toHaveURL(/\/reference\/aoe2\/civs\/britons$/);
  await expect(page.getByRole('main')).toContainText('Shepherds work +25% faster');
});

test('the AoE2 UI page labels HUD regions and compares them with WBC2', async ({ page, request }) => {
  await page.goto('/reference/aoe2');
  await page.getByRole('main').getByRole('link', { name: /^User interface/ }).click();
  await expect(page).toHaveURL(/\/reference\/aoe2\/ui$/);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('AoE2 user interface');
  await expect(page.getByRole('main')).toContainText('Not observed in play');

  const hud = page.getByRole('region', { name: 'In-game HUD, Town Center selected' });
  const image = hud.getByRole('img', { name: 'In-game HUD, Town Center selected' });
  await expect(image).toHaveAttribute('src', '/reference-assets/aoe2/ui/hud.png');
  expect(await image.evaluate(node => node.complete && node.naturalWidth)).toBe(32);
  const regions = await hud.getByRole('table').getByRole('row').count();
  await expect(hud.locator('.ui-region')).toHaveCount(regions - 1);
  await expect(hud.getByRole('row', { name: /Command grid/ })).toContainText('45, 1836');
  await expect(hud.getByRole('row', { name: /Production queue/ })).toContainText('approximate');

  const compare = page.getByRole('region', { name: 'WBC2 and AoE2 side by side' });
  await expect(compare.getByRole('img', { name: 'WBC2 HUD' })).toHaveAttribute('src', '/reference-assets/ui/hud-hero.png');
  await expect(compare.getByRole('img', { name: 'AoE2 HUD' })).toHaveAttribute('src', '/reference-assets/aoe2/ui/hud.png');
  const minimap = compare.getByRole('row', { name: /Minimap/ });
  await expect(minimap).toContainText('bottom');
  await expect(compare.getByRole('row', { name: /Idle workers/ })).toContainText('None');

  await expect(page.getByRole('region', { name: 'Screenshots to capture' })).toContainText('Town Center training three villagers');

  for (const path of ['/reference-assets/aoe2/ui/missing.png', '/reference-assets/aoe2/units.json',
    '/reference-assets/aoe2/ui/%2e%2e/index.json', '/reference-assets/aoe2/icons/units/../../units.json',
    '/api/reference/aoe2/secrets']) {
    expect((await request.get(path)).status(), path).toBe(404);
  }
});
