import { expect, test } from './hub-fixture.js';

test('clicking a province of our Etheria shows its owner, its stage and its neighbours', async ({ page }) => {
  await page.goto('/world');
  await page.getByRole('main').getByRole('link', { name: 'Provinces of Etheria' }).click();
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Provinces of Etheria', level: 1 })).toBeVisible();
  const box = await main.locator('.etheria-overlay').boundingBox();
  await page.mouse.click(box.x + box.width * 0.75, box.y + box.height * 0.25);
  const details = main.getByRole('region', { name: 'Province details' });
  await expect(details.getByRole('heading', { name: 'Coldmere' })).toBeVisible();
  await expect(details.getByText('Nobody at the start; defended by the Undead')).toBeVisible();
  await expect(details.getByText('Dig the fleet out of the ice.')).toBeVisible();
  await expect(details.getByText('Find the prize with the hero')).toBeVisible();
  await expect(page).toHaveURL(/province=coldmere/);
  await details.getByRole('button', { name: 'Siria (by sea)' }).click();
  await expect(details.getByRole('heading', { name: 'Siria' })).toBeVisible();
  await expect(details.getByText('Humans, whose capital it is')).toBeVisible();
});

test('every stage is in the list, which opens the province, and an idea can be commented', async ({ page, request }) => {
  await page.goto('/world/provinces?province=siria');
  const main = page.getByRole('main');
  const stages = main.getByRole('region', { name: 'All stages' });
  await expect(stages.getByRole('row')).toHaveCount(4);
  await stages.getByRole('button', { name: 'Southfield' }).click();
  const details = main.getByRole('region', { name: 'Province details' });
  await expect(details.getByRole('heading', { name: 'Southfield' })).toBeVisible();
  await expect(main.getByRole('combobox', { name: 'Province' })).toHaveValue('southfield');
  await details.getByRole('button', { name: /^Comment on Southfield/ }).click();
  await page.locator('#comment-form textarea').first().fill('More gold here.');
  await page.locator('#comment-form [type="submit"]').click();
  await expect(page.locator('#feedback')).toBeHidden();
  const saved = await (await request.get('/api/feedback')).json();
  expect(saved.find(item => item.text === 'More gold here.').target).toMatchObject({ path: 'world/etheria.json', field: 'provinces.2' });
});
