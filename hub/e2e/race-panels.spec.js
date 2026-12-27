import { cp } from 'node:fs/promises';
import { join } from 'node:path';
import { png } from './art-helpers.js';
import { expect, test } from './hub-fixture.js';

test('the UI page has the panel backgrounds of every civilization, and the race page leads to its own (T551)', async ({ page, request, hub }) => {
  await cp(new URL('../../content/art/screen-standard.json', import.meta.url), join(hub.content, 'art/screen-standard.json'));
  const { races } = await (await request.get('/api/catalog')).json();
  const [first, second] = races.filter(race => race.id !== 'common');
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  const unit = 'hud-panels';
  expect((await request.post('/api/art', { data: { race: first.id, unit, name: 'Panel backgrounds', kind: 'screen' } })).status()).toBe(201);
  expect((await request.post('/api/art/' + first.id + '/' + unit + '/concept/character/files?name=hero.png',
    { headers: { 'Content-Type': 'application/octet-stream' }, data: png() })).status()).toBe(201);

  await page.goto('/game/ui');
  const panels = page.getByRole('region', { name: 'Panel backgrounds' });
  await expect(panels.getByRole('link', { name: first.name, exact: true })).toHaveAttribute('href', '/production/art/' + first.id + '/' + unit);
  await expect(panels.getByRole('listitem')).toHaveCount(races.filter(race => race.id !== 'common').length);
  await expect(page.getByRole('region', { name: 'Screens' }).getByText('Panel backgrounds')).toHaveCount(0);
  // One that has none yet starts here.
  await panels.getByRole('listitem').filter({ hasText: second.name }).getByRole('button', { name: 'Draw three options' }).click();
await expect(page).toHaveURL(new RegExp('/production/art/' + second.id + '/' + unit + '$'));
  await expect(page.getByRole('region', { name: 'Flow' }).getByText('Working on it')).toBeVisible({ timeout: 25_000 });

  await page.goto('/races/' + first.id);
  await page.getByRole('link', { name: 'Panel backgrounds' }).click();
  await expect(page).toHaveURL(new RegExp('/production/art/' + first.id + '/' + unit + '$'));
  await expect(page.getByRole('region', { name: 'All options' })).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/game/ui');
  await expect(panels).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});
