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

test('the map shows the borders and names, and zooms with the wheel, the buttons, the keyboard and by dragging', async ({ page }) => {
  await page.goto('/world/provinces');
  const main = page.getByRole('main');
  const map = main.locator('.etheria-overlay');
  const view = async () => (await map.getAttribute('viewBox')).split(' ').map(Number);
  await expect(map.locator('.border')).toHaveCount(3);
  await expect(map.locator('.border.realm')).toHaveCount(2);
  await expect(map.locator('text', { hasText: 'Siria' })).toBeVisible();
  await expect(map.locator('text', { hasText: 'Coldmere' })).toBeVisible();
  expect(await view()).toEqual([0, 0, 400, 300]);
  await expect(main.getByRole('button', { name: 'Zoom out' })).toBeDisabled();

  // The place under the pointer stays where it is.
  await map.scrollIntoViewIfNeeded();
  const box = await map.boundingBox();
  await page.mouse.move(box.x + box.width * 0.75, box.y + box.height * 0.25);
  await page.mouse.wheel(0, -400);
  await expect.poll(async () => (await view())[2]).toBeLessThan(300);
  const [x, y, w, h] = await view();
  expect(x + w * 0.75).toBeCloseTo(300, 0);
  expect(y + h * 0.25).toBeCloseTo(75, 0);

  // A drag moves the map and chooses nothing; a click still chooses.
  await page.mouse.down();
  await page.mouse.move(box.x + box.width * 0.6, box.y + box.height * 0.25, { steps: 4 });
  await page.mouse.up();
  expect((await view())[0]).toBeGreaterThan(x);
  await expect(main.getByText('No province selected.')).toBeVisible();
  await page.mouse.click(box.x + box.width * 0.6, box.y + box.height * 0.25);
  await expect(main.getByRole('heading', { name: 'Coldmere' })).toBeVisible();

  await main.getByRole('button', { name: 'Whole map' }).click();
  expect(await view()).toEqual([0, 0, 400, 300]);
  await main.getByRole('button', { name: 'Zoom in' }).click();
  const closer = (await view())[2];
  expect(closer).toBeLessThan(400);
  await map.focus();
  await page.keyboard.press('+');
  expect((await view())[2]).toBeLessThan(closer);
  await page.keyboard.press('0');
  expect(await view()).toEqual([0, 0, 400, 300]);

  // Far in, a province from the list comes into view.
  for (let i = 0; i < 12; i++) await page.keyboard.press('+');
  await expect(main.getByRole('button', { name: 'Zoom in' })).toBeDisabled();
  await main.getByRole('combobox', { name: 'Province' }).selectOption({ label: 'Southfield' });
  const [left, top, wide, high] = await view();
  expect(left).toBeLessThan(300); expect(left + wide).toBeGreaterThan(300);
  expect(top).toBeLessThan(225); expect(top + high).toBeGreaterThan(225);
});
