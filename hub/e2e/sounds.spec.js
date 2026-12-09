import { expect, test } from './hub-fixture.js';

test('a unit plays two WAVs on one player and accepts sounds feedback', async ({ page, request }) => {
  await page.goto('/reference/units/0');
  const sounds = page.getByRole('region', { name: 'Sounds' });
  const select = sounds.getByRole('group', { name: 'Select' })
    .getByRole('button', { name: 'Play Select 1', exact: true });
  await expect(select).toBeVisible();
  const audio = sounds.locator('audio');
  await expect(audio).toHaveJSProperty('autoplay', false);
  await expect(audio).not.toHaveAttribute('src');
  const loaded = page.waitForResponse(response =>
    new URL(response.url()).pathname === '/reference-sounds/speech/URESSelect1.wav');
  await select.click();
  await expect(audio).toHaveAttribute('src', '/reference-sounds/speech/URESSelect1.wav');
  expect((await loaded).status()).toBe(200);
  // Compare the DOM nodes so replacing the player would fail this check.
  const firstPlayer = await audio.elementHandle();
  const next = page.waitForResponse('**/reference-sounds/speech/URESOrder1.wav');
  await sounds.getByRole('group', { name: 'Order' }).getByRole('button', { name: 'Play Order 1' }).click();
  expect((await next).status()).toBe(200);
  await expect(audio).toHaveCount(1);
  expect(await audio.evaluate((node, original) => node === original, firstPlayer)).toBe(true);
  await firstPlayer.dispose();
  await sounds.getByRole('button', { name: 'Comment on Sounds' }).click();
  await page.getByLabel('Comment', { exact: true }).fill('Review the unit sounds.');
  await page.getByRole('button', { name: 'Save comment' }).click();
  await expect(page.getByText('Comment saved.')).toBeVisible();
  const feedback = await request.get('/api/feedback');
  expect(await feedback.json()).toEqual(expect.arrayContaining([expect.objectContaining({
    target: { path: 'reverse-engineering/extracted/units-merged.json#0', field: 'sounds' },
    text: 'Review the unit sounds.',
  })]));
});

test('manual rows share unit sounds and buildings have their own sounds', async ({ page }) => {
  await page.goto('/reference/manual/0');
  await expect(page.getByRole('button', { name: 'Play Select 1', exact: true })).toBeVisible();
  await page.goto('/reference/buildings/0');
  const loaded = page.waitForResponse('**/reference-sounds/sfx/BRCX.wav');
  await page.getByRole('button', { name: 'Play Selection sound', exact: true }).click();
  const sound = page.getByRole('region', { name: 'Sounds' }).locator('audio');
  await expect(sound).toHaveAttribute('src', '/reference-sounds/sfx/BRCX.wav');
  expect((await loaded).status()).toBe(200);
});

test('unavailable sounds API leaves the record visible', async ({ page }) => {
  await page.route('**/api/reference/sounds?*', route => route.fulfill({ status: 500, json: { error: 'Failed' } }));
  await page.goto('/reference/buildings/0');
  await expect(page.getByRole('region', { name: 'Sounds' }).getByRole('status')).toHaveText('Could not load sounds.');
  await expect(page.getByRole('heading', { name: 'Code', exact: true })).toBeVisible();
});

test('a listed clip missing on disk reports a playback error', async ({ page }) => {
  await page.goto('/reference/units/0');
  const response = page.waitForResponse('**/reference-sounds/speech/URESReady.wav');
  await page.getByRole('button', { name: 'Play Ready', exact: true }).click();
  expect((await response).status()).toBe(404);
  await expect(page.getByText('Unable to play Ready.')).toBeVisible();
});

test('a unit without indexed sound shows the empty state', async ({ page }) => {
  await page.goto('/reference/units/1');
  await expect(page.getByRole('region', { name: 'Sounds' }).getByText('No sound found.', { exact: true })).toBeVisible();
});

test('a building in the catalog without sounds shows the empty state', async ({ page }) => {
  await page.goto('/reference/buildings/BRC2');
  await expect(page.getByRole('heading', { name: 'Watch Post', level: 1 })).toBeVisible();
  const sounds = page.getByRole('region', { name: 'Sounds' });
  await expect(sounds.getByText('No sound found.', { exact: true })).toBeVisible();
});
