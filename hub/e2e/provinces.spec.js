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

test('the war map has a castle at the capital and a troop that is dragged to a border or inside its lands, nowhere else', async ({ page }) => {
  await inARow(page);
  await page.goto('/world/provinces');
  const main = page.getByRole('main');
  const map = main.locator('.etheria-overlay');
  await expect(map.locator('.ground')).toHaveAttribute('href', /war\/map\.jpg$/);
  await expect(map.locator('.castle')).toHaveCount(1);
  await expect(map.locator('.castle')).toHaveAttribute('href', /war\/castle-humans\.webp$/);
  const troop = name => map.getByRole('button', { name: 'Troop of the Humans, in ' + name });
  await map.scrollIntoViewIfNeeded();
  const box = await map.boundingBox();
  const drag = async (figure, x, y) => {
    const from = await figure.boundingBox();
    await page.mouse.move(from.x + from.width / 2, from.y + from.height / 2);
    await page.mouse.down();
    await page.mouse.move(box.x + box.width * x, box.y + box.height * y, { steps: 6 });
    await expect(map.locator('.province.reach')).not.toHaveCount(0);
    await page.mouse.up();
    await expect(map.locator('.province.reach')).toHaveCount(0);
  };
  await drag(troop('Siria'), 0.75, 0.25);                                   // Coldmere does not touch the lands yet
  await expect(troop('Siria')).toBeVisible();
  await drag(troop('Siria'), 0.75, 0.75);
  await expect(troop('Southfield')).toBeVisible();
  expect(await map.getAttribute('viewBox')).toBe('0 0 400 300');            // the map itself did not move
  await drag(troop('Southfield'), 0.2, 0.5);                                // back inside its lands
  await expect(troop('Siria')).toBeVisible();
  await drag(troop('Siria'), 0.75, 0.25);                                   // from Siria over the border of Southfield
  await expect(troop('Coldmere')).toBeVisible();
  await page.reload();
  await expect(troop('Coldmere')).toBeVisible();
  await main.getByRole('button', { name: 'Start again' }).click();
  await expect(troop('Siria')).toBeVisible();
});

test('a troop moves with two clicks, with the keyboard and from the list; the satellite picture is one choice away', async ({ page }) => {
  await page.goto('/world/provinces');
  const main = page.getByRole('main');
  const map = main.locator('.etheria-overlay');
  await map.scrollIntoViewIfNeeded();
  const box = await map.boundingBox();
  await map.getByRole('button', { name: 'Troop of the Humans, in Siria' }).click();
  await expect(map.locator('.province.reach')).toHaveCount(2);
  await page.mouse.click(box.x + box.width * 0.75, box.y + box.height * 0.25);
  const north = map.getByRole('button', { name: 'Troop of the Humans, in Coldmere' });
  await expect(north).toBeVisible();
  await expect(main.getByText('No province selected.')).toBeVisible();
  await north.focus();
  await page.keyboard.press('Enter');
  await expect(map.locator('.province.reach')).toHaveCount(2);              // Siria, its own, and Southfield, to attack
  await page.keyboard.press('Escape');
  await expect(map.locator('.province.reach')).toHaveCount(0);

  const list = main.getByRole('region', { name: 'Troops' });
  const pick = list.getByRole('combobox', { name: 'Move the troop of the Humans' });
  await expect(pick.locator('optgroup[label="Attack"] option')).toHaveText(['Southfield']);
  await pick.selectOption({ label: 'Siria' });
  await expect(map.getByRole('button', { name: 'Troop of the Humans, in Siria' })).toBeVisible();
  await expect(list.getByText('Humans: 2 provinces, troop in Siria')).toBeVisible();

  await main.getByText('View', { exact: true }).click();
  await main.getByRole('combobox', { name: 'Picture' }).selectOption({ label: 'Satellite' });
  await expect(map.locator('.ground')).toHaveAttribute('href', /etheria\/map\.jpg$/);
  await expect(map.locator('.castle')).toHaveCount(1);
});

test('every border of the lands can be attacked and moves, what is farther is grey, and both grow with the lands', async ({ page }) => {
  await inARow(page);
  await page.goto('/world/provinces');
  const main = page.getByRole('main');
  const map = main.locator('.etheria-overlay');
  const state = name => map.locator('.province', { has: page.locator('title', { hasText: name }) });
  const details = main.getByRole('region', { name: 'Province details' });
  await expect(state('Siria')).toHaveClass(/yours/);
  await expect(state('Southfield')).toHaveClass(/attack/);
  await expect(state('Coldmere')).toHaveClass(/near/);
  await expect(map.locator('.swords')).toHaveCount(1);
  await expect(map.locator('.grey.near')).toHaveAttribute('mask', /url/);
  const motion = () => state('Southfield').evaluate(node => getComputedStyle(node).animationName);
  expect(await motion()).not.toBe('none');
  await main.getByRole('combobox', { name: 'Province' }).selectOption({ label: 'Coldmere' });
  await expect(details.getByText('2 steps from the lands of the Humans')).toBeVisible();

  const list = main.getByRole('region', { name: 'Troops' });
  const pick = list.getByRole('combobox', { name: 'Move the troop of the Humans' });
  await pick.selectOption({ label: 'Southfield' });
  await pick.selectOption({ label: 'Siria' });
  await expect(state('Southfield')).toHaveClass(/yours/);                    // it stays taken when the troop leaves
  await expect(state('Coldmere')).toHaveClass(/attack/);
  await expect(details.getByText('Can be attacked now by the Humans')).toBeVisible();

  await list.getByRole('button', { name: 'Undo' }).click();
  await list.getByRole('button', { name: 'Undo' }).click();
  await expect(state('Southfield')).toHaveClass(/attack/);
  await expect(list.getByRole('button', { name: 'Undo' })).toBeDisabled();

  await main.getByText('View', { exact: true }).click();
  await main.getByRole('checkbox', { name: 'Attacks and distance' }).uncheck();
  await expect(state('Coldmere')).not.toHaveClass(/near/);
  await main.getByRole('checkbox', { name: 'Attacks and distance' }).check();
  await expect(state('Southfield')).toHaveClass(/attack/);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  expect(await motion()).toBe('none');
});
