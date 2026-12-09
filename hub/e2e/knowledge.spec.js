import { expect, test } from './hub-fixture.js';

test('a draft knowledge page links to headings and offers heading feedback at 375 px', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 667 });
  await page.goto('/knowledge');
  await expect(page.getByRole('main').getByText('Draft', { exact: true })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Patrol rules' })).toBeVisible();
  await page.getByRole('link', { name: 'Patrol rules' }).click();
  const main = page.getByRole('main');
  await expect(main.getByText('Draft', { exact: true })).toBeVisible();
  const toc = main.getByRole('navigation', { name: 'On this page' });
  await expect(toc.getByRole('link')).toHaveText(['Patrol radius', 'Returning to camp']);
  const heading = main.getByRole('heading', { name: 'Returning to camp' });
  await expect(heading).toBeVisible();
  await expect(heading).not.toBeInViewport();
  await toc.getByRole('link', { name: 'Returning to camp' }).click();
  await expect(page).toHaveURL(/#section-returning-to-camp$/);
  await expect(heading).toBeInViewport();

  await page.goto('/knowledge/patrol-rules');
  await expect(heading).toBeVisible();
  await expect(heading).not.toBeInViewport();
  await page.goto('about:blank');
  await page.goto('/knowledge/patrol-rules#section-returning-to-camp');
  await expect(heading).toBeInViewport();
  await expect.poll(() => page.evaluate(() =>
    document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
  await main.getByRole('button', { name: 'Comment on Patrol rules > Returning to camp' }).click();
  await expect(page.getByRole('dialog').getByText('Patrol rules > Returning to camp', { exact: true })).toBeVisible();
});

test('double-encoded task and knowledge IDs return 404 in the browser', async ({ page }) => {
  for (const [valid, encoded] of [
    ['/tasks/T101', '/tasks/%2554101'],
    ['/knowledge/patrol-rules', '/knowledge/%2570atrol-rules'],
    ['/api/tasks/T101', '/api/tasks/%2554101'],
    ['/api/knowledge/patrol-rules', '/api/knowledge/%2570atrol-rules'],
  ]) {
    expect((await page.goto(valid)).status()).toBe(200);
    expect((await page.goto(encoded)).status()).toBe(404);
  }
});
