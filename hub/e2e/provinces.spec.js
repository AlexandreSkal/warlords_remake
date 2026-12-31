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
  await expect(details.getByText('null', { exact: false })).toHaveCount(0);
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
  await expect(map.locator('text', { hasText: 'Coldmere' })).toBeHidden();       // the map starts clean (T644)
  await main.getByText('View', { exact: true }).click();
  await main.getByRole('checkbox', { name: 'Names of the regions' }).check();
  await expect(map.locator('text', { hasText: 'Coldmere' })).toBeVisible();
  await main.getByText('View', { exact: true }).click();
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

// Coldmere lies behind Southfield here, so that one province is out of reach at the start.
async function inARow(page) {
  await page.route('**/api/world/provinces', async route => {
    const response = await route.fetch();
    const data = await response.json();
    const [siria, coldmere, southfield] = data.provinces;
    siria.sea = [];
    coldmere.sea = ['southfield'];
    southfield.sea = ['coldmere'];
    await route.fulfill({ response, json: data });
  });
}

test('banners show who holds what, stars what can be attacked, and an attack plants the banner', async ({ page }) => {
  await inARow(page);
  await page.goto('/world/provinces');
  const main = page.getByRole('main');
  const map = main.locator('.etheria-overlay');
  const banner = name => map.locator(`.banner[data-province="${name}"]`);
  const stars = name => map.locator(`.stars[data-province="${name}"]`);
  const details = main.getByRole('region', { name: 'Province details' });
  await expect(map.locator('.ground')).toHaveAttribute('href', /war\/map\.jpg$/);
  await expect(map.locator('.castle')).toHaveAttribute('href', /war\/castle-humans\.png$/);
  await expect(map.locator('.banner')).toHaveCount(1);
  await expect(banner('siria')).toHaveAttribute('href', /war\/banner-humans\.png$/);
  await expect(map.locator('.stars')).toHaveCount(1);
  await expect(stars('southfield')).toHaveCount(1);
  const motion = () => stars('southfield').locator('.star').first().evaluate(node => getComputedStyle(node).animationName);
  expect(await motion()).not.toBe('none');

  // Coldmere is not on the border: chosen, with the sword over it, but not to be attacked.
  await map.scrollIntoViewIfNeeded();
  const box = await map.boundingBox();
  const click = (x, y) => page.mouse.click(box.x + box.width * x, box.y + box.height * y);
  await click(0.75, 0.25);
  await expect(details.getByRole('heading', { name: 'Coldmere' })).toBeVisible();
  await expect(map.locator('.sword')).toBeVisible();
  await expect(details.getByRole('button', { name: /^Attack/ })).toHaveCount(0);
  await click(0.75, 0.75);
  await details.getByRole('button', { name: 'Attack with the Humans' }).click();
  await expect(banner('southfield')).toHaveAttribute('href', /war\/banner-humans\.png$/);
  await expect(details.getByText('Held by the Humans')).toBeVisible();
  await expect(stars('southfield')).toHaveCount(0);
  await expect(stars('coldmere')).toHaveCount(1);

  await page.reload();
  await expect(banner('southfield')).toBeVisible();
  await page.emulateMedia({ reducedMotion: 'reduce' });
  expect(await stars('coldmere').locator('.star').first().evaluate(node => getComputedStyle(node).animationName)).toBe('none');
});

test('the realms are listed with what they hold, and a turn can be undone or all started again', async ({ page }) => {
  await page.route('**/api/world/provinces', async route => {               // Coldmere is the capital of the Undead here
    const response = await route.fetch();
    const data = await response.json();
    Object.assign(data.provinces[1], { capital: true, owner: 'Undead' });
    await route.fulfill({ response, json: data });
  });
  await page.goto('/world/provinces?province=southfield');
  const main = page.getByRole('main');
  const map = main.locator('.etheria-overlay');
  const realms = main.getByRole('region', { name: 'Realms' });
  await expect(realms.getByRole('listitem')).toHaveText([/Humans\s*1 province/, /Undead\s*1 province/]);
  await expect(realms.getByRole('button', { name: 'Undo' })).toBeDisabled();
  await main.getByRole('button', { name: 'Attack with the Humans' }).click();
  await expect(realms.getByRole('listitem').first()).toHaveText(/Humans\s*2 provinces/);
  await expect(realms.getByRole('status')).toHaveText('Humans took Southfield.');
  await expect(map.locator('.banner')).toHaveCount(3);
  await realms.getByRole('button', { name: 'Undo' }).click();
  await expect(map.locator('.banner')).toHaveCount(2);
  await main.getByRole('button', { name: 'Attack with the Humans' }).click();
  await realms.getByRole('button', { name: 'Start again' }).click();
  await expect(map.locator('.banner')).toHaveCount(2);

  await main.getByText('View', { exact: true }).click();
  await main.getByRole('combobox', { name: 'Play as' }).selectOption('Undead');
  await expect(map.locator('.stars')).toHaveCount(1);                       // from Coldmere only Siria, by sea
  await main.getByRole('checkbox', { name: 'What can be attacked' }).uncheck();
  await expect(map.locator('.stars')).toHaveCount(0);
  await main.getByRole('checkbox', { name: 'Banners' }).uncheck();
  await expect(map.locator('.banner').first()).toBeHidden();
  await main.getByRole('combobox', { name: 'Picture' }).selectOption({ label: 'Satellite' });
  await expect(map.locator('.ground')).toHaveAttribute('href', /etheria\/map\.jpg$/);
  await expect(map.locator('.castle')).toHaveCount(2);
});
