import { expect, test } from './hub-fixture.js';

test('a unit plays the WAV selected by the user', async ({ page }) => {
  await page.goto('/reference/units/0');
  const sounds = page.getByRole('region', { name: 'Sounds' });
  const select = sounds.getByRole('button', { name: 'Select 1', exact: true });
  await expect(select).toBeVisible();
  const audio = sounds.locator('audio');
  await expect(audio).toHaveJSProperty('autoplay', false);
  await expect(audio).not.toHaveAttribute('src');
  const loaded = page.waitForResponse(response =>
    new URL(response.url()).pathname === '/reference-sounds/speech/URESSelect1.wav');
  await select.click();
  await expect(audio).toHaveAttribute('src', '/reference-sounds/speech/URESSelect1.wav');
  expect((await loaded).status()).toBe(200);
});

test('manual rows share unit sounds and buildings have their own sounds', async ({ page, request }) => {
  await page.goto('/reference/manual/0');
  await expect(page.getByRole('button', { name: 'Select 1', exact: true })).toBeVisible();
  await page.goto('/reference/buildings/0');
  await page.getByRole('button', { name: 'Selection sound', exact: true }).click();
  const sound = page.getByRole('region', { name: 'Sounds' }).locator('audio');
  await expect(sound).toHaveAttribute('src', '/reference-sounds/sfx/BRCX.wav');
  expect((await request.get('/reference-sounds/sfx/BRCX.wav')).status()).toBe(200);
});

test('a unit without indexed sound shows the empty state', async ({ page }) => {
  await page.goto('/reference/units/1');
  await expect(page.getByRole('region', { name: 'Sounds' }).getByText('No sound found')).toBeVisible();
});
