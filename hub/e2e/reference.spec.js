import { expect, test } from './hub-fixture.js';

test('unit records show an icon and manual match labels', async ({ page }) => {
  await page.goto('/reference');
  await page.getByRole('link', { name: 'Game unit records' }).click();
  const row = page.getByRole('row', { name: /Moss Sentinel/ });
  await expect(row.getByRole('cell', { name: 'Rangers', exact: true })).toBeVisible();
  await expect(row.getByRole('cell', { name: 'Matched', exact: true })).toBeVisible();
  await expect(page.getByRole('columnheader', { name: 'File', exact: true })).toHaveCount(0);
  await expect(page.getByRole('columnheader', { name: 'Raw data by file' })).toHaveCount(0);
  await expect(row.getByRole('cell', { name: 'sentinel.arm, sentinel-alt.arm' })).toBeVisible();
  const icon = row.locator('img');
  await expect(icon).toBeVisible();
  await expect.poll(() => icon.evaluate(img => img.naturalWidth)).toBeGreaterThan(0);
  await page.getByRole('checkbox', { name: 'Only units without a manual row' }).check();
  await expect(row).toHaveCount(0);
  await expect(page.getByRole('row', { name: /Meadow Strider/ }).getByRole('cell', { name: 'Neutral (animal)' })).toBeVisible();

  await page.goto('/reference');
  await page.getByRole('link', { name: 'Unmatched manual rows (1 of 2)' }).click();
  await expect(page.getByRole('link', { name: 'Dune Keeper' })).toBeVisible();
});

test('a reference record opens from the table', async ({ page }) => {
  await page.goto('/reference/units');
  const record = page.getByRole('link', { name: 'Moss Sentinel (URES)' });
  await expect(record).toBeVisible();
  await record.click();
  await expect(page).toHaveURL(/\/reference\/units\/URES$/);
  await expect(page.getByRole('heading', { name: 'Moss Sentinel (URES)', level: 1 })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Rangers', exact: true })).toBeVisible();
  await expect(page.getByText('Manual match: Matched', { exact: true })).toBeVisible();
  await expect(page.getByText('sentinel.arm, sentinel-alt.arm', { exact: true })).toBeVisible();
  const raw = page.locator('details').filter({ has: page.getByText('Raw data by file', { exact: true }) });
  await expect(raw).toHaveJSProperty('open', false);
  await raw.getByText('Raw data by file', { exact: true }).click();
  await expect(raw.getByRole('button', { name: 'Comment on Raw data by file' })).toBeVisible();
});

test('a matched manual row still opens, links to its unit, and accepts feedback', async ({ page, request }) => {
  const legacy = await request.post('/api/feedback', { data: {
    target: { path: 'reverse-engineering/extracted/units.json#0', field: null },
    text: 'Earlier manual feedback.',
  } });
  expect(legacy.status()).toBe(201);
  await page.goto('/reference/manual/0');
  await expect(page.getByRole('heading', { name: 'Moss Sentinel', level: 1 })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Moss Sentinel (URES)' })).toHaveAttribute('href', '/reference/units/0');
  await page.getByRole('button', { name: 'Comment on Moss Sentinel', exact: true }).click();
  await expect(page.getByText('Earlier manual feedback.')).toBeVisible();
  await page.getByLabel('Comment', { exact: true }).fill('Review the manual row.');
  await page.getByRole('button', { name: 'Save comment' }).click();
  await expect(page.getByText('Comment saved.', { exact: true })).toBeVisible();
  const target = { path: 'reverse-engineering/extracted/units-merged.json#0', field: 'manual_by_race.Rangers' };
  const feedback = await request.get('/api/feedback');
  expect(await feedback.json()).toEqual(expect.arrayContaining([expect.objectContaining({ target })]));
  for (const field of ['manual_by_race.Unknown', 'manual_by_race.Rangers.name']) {
    const invalid = await request.post('/api/feedback', { data: {
      target: { ...target, field }, text: 'Invalid group.',
    } });
    expect(invalid.status()).toBe(400);
  }
  await expect(page.getByRole('link', { name: 'Manual rows', exact: true })).toHaveAttribute('href', '/reference/manual');
  await expect(page.getByRole('button', { name: /^Comment on (?!Sounds$)/ })).toHaveCount(1);
  await page.goto('/reference/units/0');
  await page.getByRole('button', { name: 'Comment on Rangers', exact: true }).click();
  await expect(page.getByText('Review the manual row.')).toBeVisible();
});

test('a reference comment whose target is unresolved is flagged in its history', async ({ page }) => {
  const legacy = { path: 'reverse-engineering/extracted/units.json#0', field: null };
  await page.route('**/api/feedback', route => route.fulfill({ json: [{
    status: 'pending',
    createdAt: '2026-12-09T00:00:00Z',
    text: 'Manual feedback needs review.',
    target: { ...legacy, unresolved: true, legacy },
  }] }));
  await page.goto('/reference/manual/0');
  await page.getByRole('main').getByRole('button', { name: 'Comment on Moss Sentinel', exact: true }).click();
  const history = page.getByRole('dialog', { name: 'Feedback' });
  await expect(history.getByText('Manual feedback needs review.', { exact: true })).toBeVisible();
  await expect(history.getByText('Comment target unresolved.', { exact: true })).toBeVisible();
});

test('the reference filter finds shared units by faction', async ({ page }) => {
  await page.goto('/reference/units');
  await page.getByRole('searchbox', { name: 'Filter records' }).fill('Dwarves');
  await expect(page.getByRole('row', { name: /Ballista/ })
    .getByRole('cell', { name: 'Shared (siege/naval): Humans, Dwarves' })).toBeVisible();
  await expect(page.getByRole('row', { name: /Moss Sentinel/ })).toHaveCount(0);
});

test('the comparison picker links matched manual groups to their original rows', async ({ page }) => {
  await page.goto('/design/races/rangers/scout');
  await page.getByRole('button', { name: 'Choose a reference unit' }).click();
  const picker = page.getByRole('combobox', { name: 'Reference unit' });
  await expect(picker.getByRole('group', { name: 'Game unit records', includeHidden: true })).toContainText('Moss Sentinel');
  await expect(picker.getByRole('group', { name: 'Matched manual rows', includeHidden: true })
    .getByText('Moss Sentinel · Rangers', { exact: true })).toHaveCount(1);
  await expect(picker.getByRole('group', { name: 'Unmatched manual rows', includeHidden: true })).toContainText('Dune Keeper');
  await picker.selectOption({ label: 'Moss Sentinel · Rangers' });
  await expect(page.getByRole('link', { name: 'Open reference record' })).toHaveAttribute('href', '/reference/manual/0');
});
