import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ editableContent: true });
test.describe.configure({ mode: 'serial' });

const sheet = async (hub, id) => JSON.parse(await readFile(join(hub.content, 'balance/units', id + '.json'), 'utf8'));
const fits = page => page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth);

test('edit a Knight value in the Balance table and see it on the Knight page', async ({ page, hub }) => {
  await page.goto('/balance');
  const table = page.getByRole('table', { name: 'Unit balance' });
  await expect(table.getByRole('row')).toHaveCount(4);
  await page.getByRole('main').getByLabel('Race', { exact: true }).selectOption('humans');
  await expect(table.getByRole('row')).toHaveCount(3);
  await expect(table.getByRole('link', { name: 'Quasit' })).toBeHidden();

  // Sorting by Hits puts the Pikeman (40) before the Knight.
  await table.getByRole('button', { name: 'Hits' }).click();
  await expect(table.getByRole('columnheader', { name: 'Hits' })).toHaveAttribute('aria-sort', 'ascending');
  await expect(table.getByRole('row').nth(1)).toContainText('Pikeman');
  await table.getByRole('button', { name: 'Hits' }).click();
  await expect(table.getByRole('columnheader', { name: 'Hits' })).toHaveAttribute('aria-sort', 'descending');
  await expect(table.getByRole('row').nth(1)).toContainText('Knight');

  const combat = table.getByLabel('Knight combat');
  await combat.fill('13');
  await combat.press('Enter');
  await expect(page.getByRole('status').filter({ hasText: 'Saved Knight combat' })).toBeVisible();
  expect((await sheet(hub, 'knight')).stats.combat).toBe(13);

  await table.getByRole('link', { name: 'Knight', exact: true }).click();
  await expect(page).toHaveURL(/\/races\/humans\/units\/knight$/);
  const panel = page.getByRole('region', { name: 'Balance sheet' });
  await expect(panel.getByRole('definition').filter({ hasText: /^13$/ })).toBeVisible();
  await expect(panel.getByRole('link', { name: 'Hits' })).toHaveAttribute('href', '/attributes/hits');
  await expect(panel.getByRole('link', { name: 'Morale aura' })).toHaveAttribute('href', '/mechanics/morale-aura');
});

test('an invalid value or a file changed on disk is not saved from the table', async ({ page, hub }) => {
  await page.goto('/balance');
  const table = page.getByRole('table', { name: 'Unit balance' });
  const hits = table.getByLabel('Pikeman hits');
  await hits.fill('-3');
  await hits.press('Enter');
  await expect(hits).toHaveAttribute('aria-invalid', 'true');
  await expect(page.getByRole('status').filter({ hasText: 'Not saved' })).toBeVisible();
  expect((await sheet(hub, 'pikeman')).stats.hits).toBe(40);

  const file = join(hub.content, 'balance/units/pikeman.json');
  const agentEdit = { ...(await sheet(hub, 'pikeman')), name: 'Pikeman' };
  agentEdit.stats.speed = 10;
  await writeFile(file, JSON.stringify(agentEdit, null, 2) + '\n');
  await hits.fill('45');
  await hits.press('Enter');
  await expect(page.getByRole('status').filter({ hasText: 'changed on disk' })).toBeVisible();
  await expect(hits).toHaveValue('45');
  expect(await sheet(hub, 'pikeman')).toEqual(agentEdit);

  await page.getByRole('button', { name: 'Reload Pikeman' }).click();
  await expect(hits).toHaveValue('40');
  await expect(table.getByLabel('Pikeman speed')).toHaveValue('10');
});

test('add and remove a rule on the unit page', async ({ page, hub }) => {
  await page.goto('/races/humans/units/pikeman');
  const panel = page.getByRole('region', { name: 'Balance sheet' });
  await expect(panel.getByText('No rules yet.')).toBeVisible();
  await panel.getByLabel('Mechanic').selectOption('damage-multiplier');
  await panel.getByRole('button', { name: 'Add rule' }).click();
  await expect(panel.getByRole('link', { name: 'Damage multiplier' })).toBeVisible();
  expect((await sheet(hub, 'pikeman')).rules).toEqual([{ mechanic: 'damage-multiplier', params: { multiplier: 2 } }]);

  await panel.getByRole('button', { name: 'Remove Damage multiplier' }).click();
  await expect(panel.getByText('No rules yet.')).toBeVisible();
  expect((await sheet(hub, 'pikeman')).rules).toBeUndefined();
});

test('mechanics form one catalog with pages that link units and attributes', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/mechanics');
  const catalog = page.getByRole('region', { name: 'Mechanic catalog' });
  const combat = catalog.getByRole('region', { name: 'Combat' });
  await expect(combat.getByRole('link', { name: 'Combat', exact: true })).toHaveAttribute('href', '/mechanics/combat');
  await expect(combat.getByRole('link', { name: 'Morale aura' })).toHaveAttribute('href', '/mechanics/morale-aura');
  await expect(combat).toContainText('proposed');
  expect(await fits(page)).toBe(true);

  await combat.getByRole('link', { name: 'Morale aura' }).click();
  await expect(page.getByRole('heading', { name: 'Morale aura', level: 1 })).toBeVisible();
  await expect(page.getByRole('table', { name: 'Parameters' })).toContainText('radius');
  await expect(page.getByRole('table', { name: 'Hero Morale' })).toContainText('Combat inside');
  await expect(page.getByRole('region', { name: 'Used by' }).getByRole('link', { name: 'Knight' }))
    .toHaveAttribute('href', '/races/humans/units/knight');
  await page.getByRole('region', { name: 'Used by' }).getByRole('link', { name: 'Command' }).click();
  await expect(page).toHaveURL(/\/attributes\/command-skill$/);
  await expect(page.getByRole('main')).toContainText('CHA+CHA');
  await expect(page.getByRole('main').getByRole('link', { name: 'Morale aura' })).toHaveAttribute('href', '/mechanics/morale-aura');
  expect(await fits(page)).toBe(true);

  await page.goto('/mechanics/combat');
  await expect(page.getByRole('region', { name: 'Catalog' }).getByRole('link', { name: 'Damage multiplier' }))
    .toHaveAttribute('href', '/mechanics/damage-multiplier');
});

test('the Attributes page groups attributes by kind and Balance fits a phone', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/balance');
  await expect(page.getByRole('table', { name: 'Unit balance' })).toBeVisible();
  expect(await fits(page)).toBe(true);
  await page.goto('/attributes');
  await expect(page.getByRole('region', { name: 'Hero skills' }).getByRole('link', { name: 'Command' }))
    .toHaveAttribute('href', '/attributes/command-skill');
  await expect(page.getByRole('region', { name: 'Unit stats' }).getByRole('link', { name: 'Hits' }))
    .toHaveAttribute('href', '/attributes/hits');
});
