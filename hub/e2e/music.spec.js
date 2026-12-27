import { expect, test } from './hub-fixture.js';

test('the Music page plays each piece beside that of WBC2, one at a time (T556)', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/game/music');
  await expect(page.getByRole('heading', { level: 1, name: 'Music' })).toBeVisible();
  const intro = page.getByRole('region', { name: 'Intro' });
  await expect(intro).toContainText('In the start menu.');
  const [ours, theirs] = [intro.getByLabel('Ours, Intro'), intro.getByLabel('WBC2, Intro')];
  await ours.evaluate(node => { node.muted = true; return node.play(); });
  await theirs.evaluate(node => { node.muted = true; return node.play(); });
  await expect.poll(() => ours.evaluate(node => node.paused)).toBe(true);
  await expect(page.getByRole('region', { name: 'Ambient 1' })).toContainText('Ours: not on this computer.');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test('a comment on a piece leads back to it, and only music is served', async ({ page, request }) => {
  await page.goto('/game/music');
  const intro = page.getByRole('region', { name: 'Intro' });
  await intro.getByRole('button', { name: /^Comment/ }).click();
  await page.getByRole('textbox', { name: 'Comment' }).fill('Slower.');
  await page.locator('#comment-form').getByRole('button', { name: 'Save comment' }).click();
  await expect(intro.getByRole('button', { name: /^Comment/ })).toHaveText('Comment (1)');
  await page.goto('/production/feedback');
  await expect(page.locator('main a[href="/game/music#pieces.intro"]')).toBeVisible();
  expect((await request.get('/music-media/intro.mp3', { headers: { Range: 'bytes=0-9' } })).status()).toBe(206);
  for (const bad of ['none.mp3', 'takes', '..%2Fintro.mp3', 'intro.wav']) expect((await request.get('/music-media/' + bad)).status(), bad).toBe(404);
});
