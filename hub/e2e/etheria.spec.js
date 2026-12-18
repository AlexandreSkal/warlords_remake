import { expect, test } from './hub-fixture.js';

test('clicking a region of the Etheria map shows its bonus, rules and neighbours', async ({ page }) => {
  await page.goto('/world/etheria');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Etheria (WBC2 campaign map)', level: 1 })).toBeVisible();
  const map = main.locator('.etheria-overlay');
  const box = await map.boundingBox();
  await page.mouse.click(box.x + box.width * 0.75, box.y + box.height * 0.25);
  const details = main.getByRole('region', { name: 'Province details' });
  await expect(details.getByRole('heading', { name: 'Bonebridge' })).toBeVisible();
  await expect(details.getByText('Unlocks a new unit (Skeleton Cavalry)')).toBeVisible();
  await expect(details.getByText('No towers or walls may be built')).toBeVisible();
  await expect(details.getByText('0 crowns')).toBeVisible();
  await expect(page).toHaveURL(/province=Bonebridge/);

  await details.getByRole('button', { name: 'Siria' }).click();
  await expect(details.getByRole('heading', { name: 'Siria' })).toBeVisible();
  await expect(details.getByText('Capital of the Humans')).toBeVisible();
  await expect(main.getByRole('combobox', { name: 'Province' })).toHaveValue('0');
});

test('the province list and race legend reach every region without the mouse', async ({ page }) => {
  await page.goto('/world/etheria?province=Siria');
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'Province details' }).getByRole('heading', { name: 'Siria' })).toBeVisible();
  await main.getByRole('combobox', { name: 'Province' }).selectOption({ label: 'Sundered Isle' });
  await expect(main.getByRole('heading', { name: 'Sundered Isle' })).toBeVisible();
  const legend = main.getByRole('region', { name: 'Races' });
  await expect(legend.getByRole('button', { name: 'Daemons' })).toBeVisible();
  await legend.getByRole('button', { name: 'Siria' }).click();
  await expect(main.getByRole('heading', { name: 'Siria', level: 2 })).toBeVisible();
});
