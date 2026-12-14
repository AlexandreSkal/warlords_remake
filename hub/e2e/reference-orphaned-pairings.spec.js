import { expect, test } from './hub-fixture.js';

test.use({ comparisonsFixture: 'reference-orphaned-pairings.json' });

test('the orphan report appears once, on the Reference landing page', async ({ page }) => {
  const report = page.getByRole('region', { name: 'Orphaned pairings' });
  await page.goto('/reference');
  await expect(report).toHaveCount(1);
  await page.goto('/reference/units/URES');
  await expect(page.getByRole('heading', { name: /Sentinel/ })).toBeVisible();
  await expect(report).toHaveCount(0);
});

test('the Reference report removes missing content and reference pairings', async ({ page, request }) => {
  const scout = 'races/rangers/units/scout/unit.json';
  const pairing = await request.post('/api/comparisons', { data: { path: scout, add: 'units:URES' } });
  expect(pairing.status()).toBe(200);

  const loadFailure = route => route.fulfill({ status: 500 });
  await page.route('**/api/comparisons?orphaned', loadFailure);
  await page.goto('/reference');
  const report = page.getByRole('region', { name: 'Orphaned pairings' });
  await expect(report.getByRole('status')).toHaveText('Could not load orphaned pairings.');
  await page.unroute('**/api/comparisons?orphaned', loadFailure);
  await report.getByRole('button', { name: 'Retry' }).click();

  const missingContent = report.getByRole('listitem').filter({ hasText: 'races/rangers/units/deleted/unit.json' });
  const missingRecord = report.getByRole('listitem').filter({ hasText: 'units:REMOVED' });
  const nextRecord = report.getByRole('listitem').filter({ hasText: 'units:VANISHED' });
  await expect(report.getByRole('listitem')).toHaveCount(3);
  await expect(missingContent).toContainText('units:URES');
  await expect(missingRecord).toContainText('races/rangers/units/sentinel/unit.json');

  const remove = missingRecord.getByRole('button', { name: 'Remove' });
  const removeFailure = route => route.fulfill({ status: 500, json: { error: 'Storage unavailable.' } });
  await page.route('**/api/comparisons', removeFailure);
  await remove.click();
  await expect(report.getByRole('status')).toHaveText('Could not remove pairing. Storage unavailable.');
  await expect(remove).toBeFocused();
  await expect(remove).toBeEnabled();
  await page.unroute('**/api/comparisons', removeFailure);

  await remove.click();
  await expect(missingRecord).toHaveCount(0);
  const removeNext = nextRecord.getByRole('button', { name: 'Remove' });
  await expect(removeNext).toBeFocused();
  await expect(report.getByRole('status')).toContainText('Removed pairing');
  await removeNext.click();
  const removePrevious = missingContent.getByRole('button', { name: 'Remove' });
  await expect(removePrevious).toBeFocused();
  await removePrevious.click();
  await expect(report.getByText('No orphaned pairings.')).toBeFocused();
  await expect(report.getByRole('status')).toContainText('Removed pairing');
  await expect(report.getByText('No orphaned pairings.')).toBeVisible();
  await page.reload();
  await expect(report.getByText('No orphaned pairings.')).toBeVisible();
  const valid = await request.get('/api/comparisons', { params: { path: scout } });
  expect(await valid.json()).toEqual(['units:URES']);
});
