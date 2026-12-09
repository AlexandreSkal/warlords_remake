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

test('the phone tree lists shared levels, research, hero gates and unresolved requirements', async ({ page }) => {
  await page.goto(raceUrl + '/tech-tree');
  const tree = page.getByRole('region', { name: 'Tech tree by tier' });
  await expect(tree.getByRole('link', { name: /Watch Hall.*Level 2/ }).first()).toBeVisible();
  await expect(tree.getByText('Patrol drills', { exact: true }).first()).toBeVisible();
  await expect(tree.getByText('Hero level 4', { exact: true }).first()).toBeVisible();
  await expect(tree.getByText('Unresolved requirement: missing@3')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});
