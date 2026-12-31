import { expect, test } from './hub-fixture.js';

const vale = { id: 'vale', path: 'world/maps/vale/map.json', name: 'Vale', level: 'L_Vale', about: 'A valley.', size: { width: 252, height: 252 },
  playerSlots: 2, starts: [{ x: -70, y: -16 }, { x: 70, y: 16 }], mode: 'Match', grounds: ['grass', 'forest'],
  mines: { gold: 5, metal: 4 }, pictures: [{ file: 'whole.jpg', text: 'The whole map' }] };
const task = { id: 'T900', title: 'Look at the vale', status: 'review', category: 'Todo by user', area: ['map'], owner_action: 'Say if it stays' };

test.beforeEach(async ({ page }) => {
  const change = (address, edit) => page.route(address, async route => {
    const response = await route.fetch();
    await route.fulfill({ response, json: edit(await response.json()) });
  });
  await change('**/api/content', data => ({ ...data, maps: [...data.maps, vale] }));
  await change('**/api/tasks', () => [task, { ...task, id: 'T901', title: 'Closed one', category: 'Closed' },
    { ...task, id: 'T902', title: 'Of the Hub', area: ['hub'] }]);
  await change('**/api/world/provinces', data => ({ ...data, battlefield: 'L_Vale' }));
});

for (const width of [360, 1280]) {
  test('the maps page shows the campaign, the maps of the game and the open tasks, ' + width + ' wide', async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto('/world');
    const main = page.getByRole('main');
    await expect(main.getByRole('region', { name: 'Campaign' }).getByText('Every battle is fought on Vale')).toBeVisible();
    const open = main.getByRole('region', { name: 'Open map tasks' });
    await expect(open.getByRole('link')).toHaveText(['T900 · Look at the vale']);
    await expect(open.getByText('Say if it stays')).toBeVisible();
    const maps = main.getByRole('region', { name: 'Maps of the game' });
    await expect(maps.getByRole('link')).toHaveCount(1);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
    await maps.getByRole('link', { name: 'Vale' }).click();
    await expect(main.getByRole('heading', { name: 'Vale', level: 1 })).toBeVisible();
    await expect(main.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('listitem')).toHaveText(['Home', 'Game', 'Maps', 'Vale']);
    await expect(main.getByText('9: 5 gold, 4 metal')).toBeVisible();
    await expect(main.getByText('-70 m, -16 m and 70 m, 16 m')).toBeVisible();
  });
}

test('a province leads to the map its battle is fought on', async ({ page }) => {
  await page.goto('/world/provinces?province=siria');
  await page.getByRole('region', { name: 'Province details' }).getByRole('link', { name: 'Vale' }).click();
  await expect(page.getByRole('heading', { name: 'Vale', level: 1 })).toBeVisible();
});
