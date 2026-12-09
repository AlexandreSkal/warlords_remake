import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'reference-duplicates' });

test('duplicate matches can warn while all manual rows are matched', async ({ page }) => {
  await page.goto('/reference/manual');
  await expect(page.getByRole('status').filter({ hasText: 'duplicate manual_index' })).toBeVisible();
  await expect(page.getByText('All manual rows matched.')).toBeVisible();
});

test('feedback rejects manual links with the wrong name, group or index', async ({ request }) => {
  for (const group of ['Rangers', 'Dwarves', 'Unknown']) {
    const response = await request.post('/api/feedback', { data: {
      target: { path: 'reverse-engineering/extracted/units-merged.json#2', field: 'manual_by_race.' + group },
      text: 'Invalid manual link.',
    } });
    expect(response.status(), group).toBe(400);
  }
});
