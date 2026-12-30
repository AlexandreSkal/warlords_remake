import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'catalog', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

test('from the page of a race: start all of it, follow it and stop it (T654)', async ({ page, request, hub }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await page.goto('/races/minotaurs');
  const race = page.getByRole('region', { name: 'Whole race' });
  await expect(race.getByText(/^\d+ of \d+ finished/)).toBeVisible();
  await race.getByText('Do the whole race').first().tap();
  await race.getByLabel('What should Claude know?').fill('After the Greek myth');
  await race.getByRole('button', { name: 'Do the whole race' }).tap();
  await expect(race.getByText(/opens the next chat by itself/)).toBeVisible();
  await expect.poll(async () => readFile(join(hub.orca, 'calls.jsonl'), 'utf8').catch(() => '')).toContain('the base of the race');
  expect(await readFile(join(hub.orca, 'calls.jsonl'), 'utf8')).toContain('After the Greek myth');
  await page.reload();
  await expect(race.getByRole('list', { name: 'Working' })).toContainText('Base of the race');
  if (process.env.SHOT_RACE) await page.screenshot({ path: process.env.SHOT_RACE, fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await page.goto('/production/flow');
  await page.getByRole('link', { name: 'Whole race: minotaurs' }).tap();
  await race.getByRole('button', { name: 'Stop opening chats' }).tap();
  await expect(race.getByText('You stopped it.')).toBeVisible();
});
