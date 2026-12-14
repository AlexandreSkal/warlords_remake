import { expect, test } from './hub-fixture.js';

test.use({
  referenceFixture: 'reference-no-sounds',
  comparisonsFixture: 'reference-unavailable-pairings.json',
});
test('the report warns about missing data and preserves unchecked pairings', async ({ page, request }) => {
  const scout = 'races/rangers/units/scout/unit.json';
  await page.goto('/reference');
  const report = page.getByRole('region', { name: 'Orphaned pairings' });
  await expect(report.getByText('Could not check units: reference data is missing.')).toBeVisible();
  await expect(report.getByText('No orphaned pairings.')).toBeVisible();
  await expect(report.getByRole('button', { name: 'Remove pairing' })).toHaveCount(0);
  const valid = await request.get('/api/comparisons', { params: { path: scout } });
  expect(await valid.json()).toEqual(['units:URES']);
});

