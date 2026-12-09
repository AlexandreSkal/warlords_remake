import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

async function expectNoOverflow(page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
}

test('a conquest region without a battle map has no map comment control', async ({ page }) => {
  await page.goto('/world/campaign');
  const region = page.getByRole('main').getByRole('list', { name: 'Regions' })
    .getByRole('listitem').filter({
      has: page.getByRole('heading', { name: 'South Marsh (no map)', exact: true }),
    });
  await expect(region.getByRole('heading', { name: 'South Marsh (no map)', exact: true })).toBeVisible();
  await expect(region.getByText('No battle map yet.', { exact: true })).toBeVisible();
  await expect(region.getByRole('button', { name: 'Comment on South Marsh map', exact: true })).toHaveCount(0);
  await expectNoOverflow(page);
});

test('an empty conquest map shows that there are no regions yet', async ({ page }) => {
  await page.route('**/api/content', async route => {
    const response = await route.fetch();
    const content = await response.json();
    const world = content.worlds.find(item => item.path === 'world/world.json');
    world.regions = [];
    await route.fulfill({ response, json: content });
  });
  await page.goto('/world/campaign');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'World map', level: 1 })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Regions' }).getByText('No regions yet.', { exact: true })).toBeVisible();
  await expectNoOverflow(page);
});

test('a battle map lists its placed neutral objects', async ({ page }) => {
  await page.goto('/world/maps/crossing');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'River Crossing', level: 1 })).toBeVisible();
  await expect(main.getByRole('img', { name: 'River Crossing preview' })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Neutral objects' }).getByRole('link', { name: 'Gold Mine' })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Neutral units' }).getByRole('link', { name: 'Wolf' })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'Gold Mine' }).click();
  await expect(main.getByRole('heading', { name: 'Gold Mine', level: 1 })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Income' }).getByText('gold', { exact: true })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Income' }).getByText('5', { exact: true })).toBeVisible();
  await expectNoOverflow(page);
});

test('the neutral catalogue links to creature stats on a phone', async ({ page }) => {
  await page.goto('/world/neutral');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Neutrals', level: 1 })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'Neutral units', exact: true }).click();
  await expect(main.getByRole('heading', { name: 'Neutral units', level: 1 })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'Wolf', exact: true }).click();
  await expect(main.getByRole('region', { name: 'Stats' }).getByText('20', { exact: true })).toBeVisible();
  const model = main.getByRole('region', { name: 'Model' });
  await model.scrollIntoViewIfNeeded();
  await expect(model.getByText('1 triangle', { exact: true })).toBeVisible();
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
  await main.getByRole('heading', { name: 'Riverlands', level: 3 })
    .getByRole('link', { name: 'Riverlands', exact: true }).click();
  await expect(main.getByRole('heading', { name: 'Riverlands', level: 1 })).toBeVisible();
  await expect(main.getByRole('link', { name: 'North Hill' })).toHaveAttribute('href', '/world/hill');
  await expect(main.getByRole('link', { name: 'Rangers' })).toBeVisible();
  await expect(main.getByText('Gold: 5', { exact: true })).toBeVisible();
  await expectNoOverflow(page);
  await main.getByRole('link', { name: 'River Crossing' }).click();
  await expect(main.getByRole('heading', { name: 'River Crossing', level: 1 })).toBeVisible();
});
