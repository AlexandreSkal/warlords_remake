import { readFile, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test('saving a race comment writes pending feedback to the fixture directory', async ({ page, request, hub }) => {
  const existing = await request.post('/api/feedback', {
    data: { target: { path: 'races/rangers/race.json', field: null }, text: 'Keep the existing comment.' },
  });
  expect(existing.ok()).toBe(true);
  await page.goto('/design/races');
  const race = page.getByRole('link', { name: 'Rangers' });
  await expect(race).toBeVisible();
  await race.click();
  await page.getByRole('button', { name: 'Comment on Rangers', exact: true }).click();
  const dialog = page.getByRole('dialog', { name: 'Feedback' });
  await dialog.getByLabel('Comment', { exact: true }).fill('Give scouts a wider patrol radius.');
  await dialog.getByLabel('Suggested change (optional)').fill('Try six tiles.');
  const before = await readdir(hub.feedback);
  await dialog.getByRole('button', { name: 'Save comment' }).click();
  await expect(dialog).toBeHidden();
  await expect(page.getByText('Comment saved.', { exact: true })).toBeVisible();

  const after = await readdir(hub.feedback);
  const added = after.filter(filename => !before.includes(filename));
  expect(added).toHaveLength(1);
  expect(after).toEqual(expect.arrayContaining(before));
  const [filename] = added;
  expect(filename).toMatch(/^[a-f0-9-]+\.json$/);
  expect(JSON.parse(await readFile(join(hub.feedback, filename), 'utf8'))).toMatchObject({
    target: { path: 'races/rangers/race.json', field: null },
    text: 'Give scouts a wider patrol radius.',
    suggestion: 'Try six tiles.',
    status: 'pending',
  });
});

for (const [count, label] of [[1, '1 pending comment'], [2, '2 pending comments']]) {
  test('Update submits a POST and reports ' + label, async ({ page }) => {
    // Intercept before navigation so the real agent hook cannot run.
    let update;
    await page.route('**/api/update', async route => {
      update = { method: route.request().method(), body: route.request().postDataJSON() };
      await route.fulfill({ json: { pendingIds: Array.from({ length: count }, (_, index) => 'fixture-' + index) } });
    });
    await page.goto('/');
    await page.getByRole('button', { name: 'Update', exact: true }).click();
    await expect(page.getByText('Update request saved with ' + label + '.', { exact: true })).toBeVisible();
    expect(update).toEqual({ method: 'POST', body: {} });
  });
}

test('the fixture server disables Claude and keeps Update logs in its temporary directory', async ({ request, hub }) => {
  const feedback = await request.post('/api/feedback', {
    data: { target: { path: 'races/rangers/race.json', field: null }, text: 'Check the scout patrol.' },
  });
  expect(feedback.ok()).toBe(true);

  const update = await request.post('/api/update', { data: {} });
  expect(update.status()).toBe(503);
  const { error } = await update.json();
  const filename = error.match(/Log: (update-[\w.-]+\.log)$/)?.[1];
  expect(filename).toBeDefined();
  expect(await readFile(join(hub.logs, filename), 'utf8')).toContain('claude-disabled');
});
