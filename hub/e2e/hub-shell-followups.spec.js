import { get } from 'node:http';
import { expect, test } from './hub-fixture.js';

test('malformed legacy request targets cannot redirect off the Hub', async ({ hub }) => {
  for (const path of ['//evil.example/design', '/design/races/%2e%2e/x', '/models/a%2Fb']) {
    const result = await new Promise((resolve, reject) => {
      get(hub.baseURL, { path }, response => {
        response.resume();
        resolve(response);
      }).on('error', reject);
    });
    if (result.statusCode === 307) expect(result.headers.location, path).toMatch(/^\/(?![/\\])/);
  }
});

test('the inbox announces the filtered count separately from the table', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production/feedback');
  const inbox = page.getByRole('region', { name: 'Comments' });
  const table = inbox.getByRole('table', { name: 'Feedback comments' });
  const search = inbox.getByRole('searchbox', { name: 'Filter comments' });
  await expect(table).toBeVisible();
  await expect(inbox.getByText('Filter comments', { exact: true })).toBeVisible();
  expect(await table.evaluate(element => element.closest('[aria-live]:not([aria-live="off"]), [role="status"]') === null))
    .toBe(true);
  await search.fill('No matching fixture');
  await expect(inbox.getByRole('status')).toHaveText('0 comments');
  await expect(table).toBeHidden();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('ArrowLeft changes the rendered model when the canvas has focus', async ({ page }) => {
  await page.goto('/races/rangers/units/scout#model');
  const canvas = page.getByLabel('Interactive 3D model');
  await canvas.focus();
  const before = await canvas.screenshot();
  await canvas.press('ArrowLeft');
  await expect.poll(async () => (await canvas.screenshot()).equals(before)).toBe(false);
});
