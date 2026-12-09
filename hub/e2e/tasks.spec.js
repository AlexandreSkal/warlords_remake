import { expect, test } from './hub-fixture.js';

test('the task board groups tasks and restores Closed after a click and reload', async ({ page }) => {
  await page.goto('/tasks');
  const menu = page.getByRole('navigation', { name: 'Main navigation' });
  await expect(menu.getByRole('link', { name: 'Tasks', exact: true })).toHaveAttribute('aria-current', 'page');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { level: 2 })).toHaveText(['Update status', 'Todo by user (1)', 'Working (1)', 'Open (1)']);
  await expect(main.getByRole('link', { name: /Approve the map/ })).toBeVisible();
  await expect(main.getByRole('link', { name: /Tune patrol speed/ })).toBeVisible();
  await expect(main.getByRole('link', { name: /Define patrol routes/ })).toBeVisible();

  const closed = main.getByText('Closed (1)', { exact: true });
  const card = main.getByText(/Survey the ford/);
  await expect(closed).toBeVisible();
  await expect(card).toBeAttached();
  await expect(card).toBeHidden();
  await closed.click();
  await expect(card).toBeVisible();
  await page.reload();
  await expect(card).toBeVisible();
  await closed.click();
  await expect(card).toBeHidden();
  await page.reload();
  await expect(closed).toBeVisible();
  await expect(card).toBeAttached();
  await expect(card).toBeHidden();
});

test('Closed opens with the keyboard when localStorage is unavailable', async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get() { throw new DOMException('Storage disabled', 'SecurityError'); },
    });
  });
  await page.goto('/tasks');
  const closed = page.getByText('Closed (1)', { exact: true });
  const card = page.getByText(/Survey the ford/);
  await expect(closed).toBeVisible();
  await expect(card).toBeAttached();
  await expect(card).toBeHidden();
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to main content' })).toBeFocused();
  await page.keyboard.press('Enter');
  for (let press = 0; press < 10 && !(await closed.evaluate(el => el === document.activeElement)); press++) {
    await page.keyboard.press('Tab');
  }
  await expect(closed).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(card).toBeVisible();
  await page.reload();
  await expect(closed).toBeVisible();
  await expect(card).toBeAttached();
  await expect(card).toBeHidden();
});

test('the task board and API hide symlinked tasks', async ({ page, request, hub }) => {
  test.skip(!hub.taskSymlink, 'Windows does not grant file symlink creation');
  await page.goto('/tasks');
  await expect(page.getByRole('link', { name: /T098|External task/ })).toHaveCount(0);
  expect((await page.goto('/tasks/T098')).status()).toBe(404);
  expect((await request.get('/api/tasks/T098')).status()).toBe(404);
  const index = await request.get('/api/tasks');
  expect(index.ok()).toBe(true);
  const tasks = await index.json();
  expect(tasks.map(task => task.id)).not.toContain('T098');
});

test('the Tasks menu stays current on a task detail page', async ({ page }) => {
  await page.goto('/tasks/T101');
  await expect(page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('link', { name: 'Tasks', exact: true })).toHaveAttribute('aria-current', 'page');
});
