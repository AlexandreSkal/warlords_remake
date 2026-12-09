import { expect, test } from './hub-fixture.js';

const unitUrl = '/races/rangers/units/scout';

test.use({ viewport: { width: 360, height: 640 } });

test('the race roster links by tier to its unit', async ({ page }) => {
  expect((await page.goto('/races/rangers')).status()).toBe(200);
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Rangers', level: 1 })).toBeVisible();
  const roster = main.getByRole('region', { name: 'Roster' });
  await expect(roster.getByRole('heading', { name: 'Tier 1' })).toBeVisible();
  await expect(roster.getByRole('link', { name: 'Scout' })).toHaveAttribute('href', unitUrl);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('the model shows its missing clip and expands with keyboard focus restored', async ({ page }) => {
  expect((await page.goto(unitUrl + '#model')).status()).toBe(200);
  const model = page.getByRole('region', { name: 'Model' });
  await expect(model).toBeFocused();
  await expect(model.getByLabel('Interactive 3D model')).toBeVisible();
  await expect(model.getByText('1 triangle', { exact: true })).toBeVisible();
  await expect(model.getByText('missing: death', { exact: true })).toBeVisible();
  const expand = model.getByRole('button', { name: 'Expand', exact: true });
  await expand.click();
  const expanded = page.getByRole('dialog', { name: 'Scout model' });
  await expect(expanded.getByLabel('Interactive 3D model')).toBeVisible();
  await expanded.getByRole('button', { name: 'Top', exact: true }).click();
  await page.keyboard.press('Escape');
  await expect(expanded).toBeHidden();
  await expect(expand).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('the model shows a thumbnail when WebGL is unavailable', async ({ page }) => {
  await page.addInitScript(() => {
    const original = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type, ...args) {
      return type.startsWith('webgl') ? null : original.call(this, type, ...args);
    };
  });
  expect((await page.goto(unitUrl + '#model')).status()).toBe(200);
  const model = page.getByRole('region', { name: 'Model' });
  await expect(model.getByText(/WebGL unavailable/)).toBeVisible();
  const thumbnail = model.getByRole('img', { name: 'Scout thumbnail' });
  await expect(thumbnail).toBeVisible();
  await expect.poll(() => thumbnail.evaluate(image => image.naturalWidth)).toBeGreaterThan(0);
});

test('a nested armor comment reaches the inbox alongside an orphan', async ({ page, request }) => {
  expect((await page.goto(unitUrl)).status()).toBe(200);
  await page.getByRole('button', { name: 'Comment on Scout stats.armor.fire', exact: true }).click();
  const dialog = page.getByRole('dialog', { name: 'Feedback' });
  await dialog.getByLabel('Comment', { exact: true }).fill('Check fire armor.');
  await dialog.getByRole('button', { name: 'Save comment' }).click();
  await expect(dialog).toBeHidden();
  const records = await (await request.get('/api/feedback')).json();
  expect(records.find(item => item.text === 'Check fire armor.').target).toEqual({
    path: 'races/rangers/units/scout/unit.json', field: 'stats.armor.fire',
  });
  expect((await page.goto('/production/feedback')).status()).toBe(200);
  const inbox = page.getByRole('main').getByRole('region', { name: 'Comments' });
  await expect(inbox.getByRole('row', { name: /Scout.*stats\.armor\.fire.*Check fire armor/ })).toBeVisible();
  await expect(inbox.getByRole('row', { name: /Orphaned.*Removed unit needs review/ })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});
