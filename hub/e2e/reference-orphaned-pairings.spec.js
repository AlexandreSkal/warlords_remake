import { expect, test } from './hub-fixture.js';

test.use({ comparisonsFixture: 'reference-orphaned-pairings.json' });

test('the Reference report removes missing content and reference pairings', async ({ page, request }) => {
  const scout = 'races/rangers/units/scout/unit.json';
  const pairing = await request.post('/api/comparisons', { data: { path: scout, add: 'units:URES' } });
  expect(pairing.status()).toBe(200);

  await page.goto('/reference/units/URES');
  const report = page.getByRole('region', { name: 'Orphaned pairings' });
  const missingContent = report.getByRole('listitem').filter({ hasText: 'races/rangers/units/deleted/unit.json' });
  const missingRecord = report.getByRole('listitem').filter({ hasText: 'units:REMOVED' });
  await expect(report).toBeVisible();
  await expect(report.getByRole('listitem')).toHaveCount(2);
  await expect(missingContent).toContainText('units:URES');
  await expect(missingRecord).toContainText('races/rangers/units/sentinel/unit.json');

  await missingContent.getByRole('button', { name: 'Remove' }).click();
  await expect(missingContent).toHaveCount(0);
  await missingRecord.getByRole('button', { name: 'Remove' }).click();
  await expect(report.getByText('No orphaned pairings.')).toBeVisible();
  await page.reload();
  await expect(report.getByText('No orphaned pairings.')).toBeVisible();
  const valid = await request.get('/api/comparisons', { params: { path: scout } });
  expect(await valid.json()).toEqual(['units:URES']);
});
