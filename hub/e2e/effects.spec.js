import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test('the Effects page shows our film beside what the other games do', async ({ page }) => {
  await page.goto('/races');
  await page.getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: 'Effects' }).click();
  await expect(page).toHaveURL(/\/game\/effects$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Effects' })).toBeVisible();

  const blood = page.getByRole('region', { name: 'Blood', exact: true });
  await expect(blood).toContainText('In Unreal');
  await expect(blood).toContainText('Someone was hurt here.');
  await expect(blood).toContainText('A stain stays on the ground.');
  await expect(blood).toContainText('Age of Empires IV');
  await expect(blood).toContainText('Almost none.');
  const film = blood.locator('video').first();
  await expect(film).toHaveAttribute('src', '/effects-media/blood.mp4');
  await expect(film).toHaveAttribute('poster', '/effects-media/blood.jpg?w=480');
  await expect.poll(() => film.evaluate(node => node.readyState)).toBeGreaterThan(0);

  const arrow = page.getByRole('region', { name: 'Arrow trail' });
  await expect(arrow).toContainText('Idea');
  await expect(arrow.locator('video')).toHaveCount(0);
  await expect(page.getByRole('link', { name: 'Interview' })).toHaveAttribute('href', 'https://example.com/aoe4');
});

test('the owner has an effect made again and answers Claude there (T536)', async ({ page, request, hub }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/game/effects');
  await page.request.post('/api/devices/pair', { data: { code } });
  await page.reload();
  const blood = page.getByRole('region', { name: 'Blood', exact: true });
  await blood.getByText('Redo this effect', { exact: true }).first().click();
  await blood.getByLabel('What should change?').fill('Darker and thicker');
  await blood.getByRole('button', { name: 'Start the chat' }).click();
  await expect(blood.locator('.status-badge')).toBeVisible();
  await expect(blood.getByRole('button', { name: 'Start the chat' })).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'Fireball' }).getByText('Redo this effect')).toBeVisible();
  await expect(page.getByRole('region', { name: 'Arrow trail' }).getByText('Make this effect')).toBeVisible();
  const calls = async verb => (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8')).trim().split('\n').map(line => JSON.parse(line)).filter(args => args[1] === verb).map(args => args.join(' '));
  expect((await calls('launch')).at(-1)).toContain('Darker and thicker');

  await blood.locator('.run-details summary').click();
  await blood.getByLabel('Answer Claude').fill('A little less');
  await blood.getByRole('button', { name: 'Send' }).click();
  await expect.poll(async () => (await calls('send').catch(() => [])).at(-1) ?? '').toContain('A little less');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test('a decision takes a comment that leads back to the page', async ({ page }) => {
  await page.goto('/game/effects');
  const question = page.getByRole('region', { name: 'How much blood?' });
  await expect(question).toContainText('Keep some.');
  await question.getByRole('button', { name: /^Comment/ }).click();
  await page.getByRole('textbox', { name: 'Comment' }).fill('Keep it.');
  await page.locator('#comment-form').getByRole('button', { name: 'Save comment' }).click();
  await expect(question.getByRole('button', { name: /^Comment/ })).toHaveText('Comment (1)');
  await page.goto('/production/feedback');
  await expect(page.locator('main a[href="/game/effects#questions.blood-level"]')).toBeVisible();
});

test('what the owner decided leaves the open list', async ({ page }) => {
  await page.goto('/game/effects');
  await expect(page.getByRole('heading', { level: 2 })).toHaveText(['To decide', 'Effects of our game', 'Decided', 'What the other games do']);
  const bodies = page.getByRole('region', { name: 'How long do the dead stay?' });
  await expect(bodies).toContainText('Decided: 30 seconds, at most 200');
  await expect(bodies).not.toContainText('Suggestion');
});

test('films are served in parts and nothing else is reachable', async ({ request }) => {
  const part = await request.get('/effects-media/blood.mp4', { headers: { Range: 'bytes=0-9' } });
  expect(part.status()).toBe(206);
  expect(part.headers()['content-type']).toBe('video/mp4');
  expect((await part.body()).length).toBe(10);
  expect((await request.get('/effects-media/blood.jpg')).headers()['content-type']).toBe('image/jpeg');
  for (const bad of ['library.json', 'none.mp4', '..%2Flibrary.json', '..%2F..%2Feffects%2Fblood.mp4']) {
    expect((await request.get('/effects-media/' + bad)).status(), bad).toBe(404);
  }
});

test('a broken file is explained, not a blank page', async ({ page, hub }) => {
  const file = join(hub.content, 'effects/library.json');
  const good = await readFile(file, 'utf8');
  try {
    await writeFile(file, '{ nope');
    await page.goto('/game/effects');
    await expect(page.locator('main')).toContainText('effects/library.json');
  } finally {
    await writeFile(file, good);
  }
});
