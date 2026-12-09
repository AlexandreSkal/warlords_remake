import { expect, test } from './hub-fixture.js';

const raceUrl = '/races/rangers';

test.use({ viewport: { width: 360, height: 640 } });

test('the shared building changes level by arrow and saves a nested cost comment', async ({ page, request }) => {
  await page.goto(raceUrl + '/buildings/hall');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Watch Hall', level: 1 })).toBeVisible();
  await expect(main.getByText('Shared', { exact: true })).toBeVisible();
  const tabs = main.getByRole('tablist', { name: 'Building levels' });
  const first = tabs.getByRole('tab', { name: 'Level 1' });
  await first.focus();
  await first.press('ArrowRight');
  await expect(tabs.getByRole('tab', { name: 'Level 2', selected: true })).toBeFocused();
  const panel = main.getByRole('tabpanel', { name: 'Level 2' });
  await expect(panel.getByText('working', { exact: true })).toBeVisible();
  await expect(panel.getByText('Unresolved requirement: missing@3')).toBeVisible();
  await panel.getByRole('button', { name: 'Comment on Watch Hall levels.1.cost.gold' }).click();
  const dialog = page.getByRole('dialog', { name: 'Feedback' });
  await dialog.getByLabel('Comment', { exact: true }).fill('Review the Watch Hall upgrade cost.');
  await dialog.getByRole('button', { name: 'Save comment' }).click();
  await expect(dialog).toBeHidden();
  const comments = await (await request.get('/api/feedback')).json();
  expect(comments.find(item => item.text === 'Review the Watch Hall upgrade cost.').target).toEqual({
    path: 'buildings/shared/hall/building.json', field: 'levels.1.cost.gold',
  });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('a level lists units that require it without being produced there', async ({ page }) => {
  await page.goto(raceUrl + '/buildings/hall?level=2');
  const level = page.getByRole('tabpanel', { name: 'Level 2' });
  await expect(level.getByRole('link', { name: 'Sentinel', exact: true })).toBeVisible();
});

test('the phone tree lists shared levels, research, hero gates and unresolved requirements', async ({ page }) => {
  await page.goto(raceUrl + '/tech-tree');
  const tree = page.getByRole('region', { name: 'Tech tree by tier' });
  await expect(tree.getByRole('link', { name: /Watch Hall.*Level 2/ }).first()).toBeVisible();
  await expect(tree.getByText('Patrol drills', { exact: true }).first()).toBeVisible();
  await expect(tree.getByText('Hero level 4', { exact: true }).first()).toBeVisible();
  await expect(tree.getByText('Unresolved requirement: missing@3')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test.describe('desktop tree', () => {
  test.use({ viewport: { width: 820, height: 800 }, deviceScaleFactor: 2 });

  test('tiers sit side by side and prerequisite links focus their destination', async ({ page }) => {
    await page.goto(raceUrl + '/tech-tree');
    const tree = page.getByRole('region', { name: 'Tech tree by tier' });
    const first = tree.getByRole('region', { name: 'Tier 1' });
    const second = tree.getByRole('region', { name: 'Tier 2' });
    await expect(second).toBeVisible();
    const left = await first.boundingBox();
    const right = await second.boundingBox();
    expect(right.x).toBeGreaterThanOrEqual(left.x + left.width);
    expect(right.y).toBe(left.y);
    const prerequisite = second.getByRole('link', { name: /Watch Hall.*Level 1/ });
    await prerequisite.click();
    await expect(page).toHaveURL(/#tech-node-hall@1$/);
    const destination = first.getByRole('listitem').filter({
      has: page.getByRole('link', { name: /Watch Hall.*Level 1/ }),
    });
    await expect(destination).toHaveAttribute('tabindex', '-1');
    await expect(destination).toBeFocused();
  });

  test('the edge canvas uses the full scrolling width at device resolution', async ({ page }) => {
    await page.setViewportSize({ width: 710, height: 800 });
    await page.goto(raceUrl + '/tech-tree');
    const graph = page.getByRole('group', { name: 'Tech tree dependencies' });
    await expect.poll(() => graph.evaluate(element => {
      const canvas = element.querySelector('canvas');
      const bounds = canvas.getBoundingClientRect();
      return {
        fullWidth: Math.round(bounds.width) === element.scrollWidth,
        scrollable: element.scrollWidth > element.clientWidth,
        bitmapWidth: canvas.width === Math.round(bounds.width * devicePixelRatio),
        bitmapHeight: canvas.height === Math.round(bounds.height * devicePixelRatio),
      };
    })).toEqual({ fullWidth: true, scrollable: true, bitmapWidth: true, bitmapHeight: true });
  });
});

test('the tech tree retries a failed request in its own panel', async ({ page }) => {
  await page.route('**/api/tech-tree?race=rangers', route => route.fulfill({ status: 503 }), { times: 1 });
  await page.goto(raceUrl + '/tech-tree');
  const tree = page.getByRole('region', { name: 'Tech tree by tier' });
  await expect(tree.getByRole('status')).toHaveText('Could not load the tech tree.');
  await expect(page.getByRole('region', { name: 'WBC2 reference' })).toBeVisible();
  await tree.getByRole('button', { name: 'Retry' }).click();
  await expect(tree.getByRole('region', { name: 'Tier 1' })).toBeVisible();
});

test('the content API and race tree prefer the local building over its shared namesake', async ({ request }) => {
  const content = await (await request.get('/api/content')).json();
  expect(content.units.find(unit => unit.race === 'rangers' && unit.id === 'sentinel').derivedTier).toBe(3);
  const tree = await (await request.get('/api/tech-tree?race=rangers')).json();
  expect(tree.nodes.find(node => node.id === 'post@3')).toMatchObject({ tier: 3, shared: false });
  expect(tree.nodes.some(node => node.id === 'post@4')).toBe(false);
  expect(tree.nodes.find(node => node.id === 'unit:sentinel').requires).toContain('post@3');
});
