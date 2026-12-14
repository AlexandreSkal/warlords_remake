import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

async function fitsPhone(page) {
  expect(await page.evaluate(() =>
    document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
}

test('the decision breadcrumb identifies the record', async ({ page }) => {
  await page.goto('/design/decisions/patrol-radius');
  const breadcrumb = page.getByRole('navigation', { name: 'Breadcrumb' });
  await expect(breadcrumb.getByRole('listitem').and(page.locator('[aria-current="page"]')))
    .toHaveText('Patrol radius settled');
});

test('an unknown decision shows the shared missing page', async ({ page }) => {
  await page.goto('/design/decisions/unknown-decision');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Page not found' })).toBeVisible();
  await expect(main.getByRole('link', { name: 'Back to Decisions' })).toHaveAttribute('href', '/design/decisions');
});

test('a decision ignores a malformed date', async ({ page }) => {
  await page.goto('/design/decisions/scout-patrol');
  const record = page.getByRole('region', { name: 'Record' });
  await expect(record.getByText('Confirm the scout patrol range.')).toBeVisible();
  await expect(record.getByText('soon', { exact: false })).toHaveCount(0);
});

test('a decision shows Changes alongside its Record panel', async ({ page }) => {
  await page.goto('/design/decisions/patrol-radius');
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'Changes' }).getByText('No recorded changes.')).toBeVisible();
  await expect(main.getByRole('region', { name: 'Record' })
    .getByRole('region', { name: 'Changes' })).toHaveCount(0);
});

test('a recorded decision links to its question and the guide shows it as decided', async ({ page }) => {
  await page.goto('/design/decisions');
  const main = page.getByRole('main');
  await expect(main.getByRole('link', { name: 'Patrol radius settled' })).toBeVisible();
  await expect(main.getByRole('listitem').filter({ hasText: 'Patrol radius settled' })
    .getByText('2026-12-09', { exact: true }).and(page.locator('time')))
    .toHaveAttribute('datetime', '2026-12-09');
  await fitsPhone(page);
  await main.getByRole('link', { name: 'Patrol radius settled' }).click();
  await expect(main.getByRole('heading', { name: 'Patrol radius settled' })).toBeVisible();
  await fitsPhone(page);
  const question = main.getByRole('link', { name: 'Patrol rules · Patrol radius' });
  await expect(question).toHaveAttribute('href', '/guide/patrol-rules#section-patrol-radius');
  await question.click();
  const badge = main.getByRole('link', { name: 'Decided: Patrol radius settled' });
  await expect(badge).toHaveAttribute('href', '/design/decisions/patrol-radius');
  await expect(badge).toHaveClass('badge-decided');
  await expect(badge.and(page.locator('p > a'))).toBeVisible();
  await expect(main.getByRole('heading', { name: 'Patrol radius', exact: true })).toBeFocused();
  await fitsPhone(page);
});

test('vision shows the decided match length and links to its research', async ({ page }) => {
  await page.goto('/design/vision');
  const vision = page.getByRole('main');
  const length = vision.getByRole('region', { name: 'Target match length' });
  await expect(length.getByText('25 minutes per skirmish.')).toBeVisible();
  await expect(length.getByRole('link', { name: 'Core gameplay loop' })).toHaveAttribute('href', '/guide/core-loop');
  await expect(vision.getByRole('region', { name: 'Pillars' }).getByText('Decision pending.')).toBeVisible();
  await fitsPhone(page);
});

test('the guide marks each listed question and links recorded decisions', async ({ page }) => {
  await page.goto('/design/decisions/target-match-length');
  const main = page.getByRole('main');
  await main.getByRole('link', { name: /How long does a skirmish last/ }).click();
  await expect(page).toHaveURL(/\/guide\/core-loop#question-open-questions-1$/);
  await expect(main.getByRole('listitem').filter({ hasText: 'How long does a skirmish last?' })).toBeFocused();
  await expect(main.getByRole('listitem').filter({ hasText: 'How long does a skirmish last?' })
    .getByRole('link', { name: 'Decided: Skirmish length' })).toBeVisible();
  const open = main.getByRole('listitem').filter({ hasText: 'When do reinforcements arrive?' })
    .getByText('Open', { exact: true });
  await expect(open).toHaveClass('badge-open');
  await expect(open).toHaveCSS('border-top-style', 'dashed');
});
