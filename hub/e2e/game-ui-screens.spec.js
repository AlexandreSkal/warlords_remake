import { cp } from 'node:fs/promises';
import { join } from 'node:path';
import { png } from './art-helpers.js';
import { expect, test } from './hub-fixture.js';

test('a screen of the game has its flow in the UI page: options side by side, versions and approval (T538)', async ({ page, request, hub }) => {
  await cp(new URL('../../content/art/screen-standard.json', import.meta.url), join(hub.content, 'art/screen-standard.json'));
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await page.goto('/game/ui');
  const screens = page.getByRole('region', { name: 'Screens' });
  await screens.getByLabel('Name').fill('Match HUD');
  await screens.getByRole('button', { name: 'New screen' }).click();
  await expect(page).toHaveURL(/\/production\/art\/ui\/match-hud$/);
  const add = async (slot, name, version) => expect((await request.post('/api/art/ui/match-hud/' + slot + '/files?name=' + name + (version ? '&version=' + version : ''),
    { headers: { 'Content-Type': 'application/octet-stream' }, data: png() })).status()).toBe(201);
  for (const letter of 'abcd') {
    await add('concept/option-' + letter, 'hero.png');
    await add('concept/option-' + letter, 'build.png', 'v001');
  }
  await page.reload();
  await expect(page.getByRole('region', { name: 'Flow' }).getByRole('button', { name: 'Choose Option D' })).toBeVisible();
  // While they are in the flow to be chosen, the page does not repeat them.
  await expect(page.getByRole('region', { name: 'All options' }).getByRole('article')).toHaveCount(0);
  await add('concept/character', 'hero.png');
  await add('concept/character', 'build.png', 'v001');
  await page.reload();
  const flow = page.getByRole('region', { name: 'Flow' });
  await expect(flow.getByRole('button', { name: 'Approve and build it in Unreal' })).toBeVisible();
  await expect(flow.getByRole('img', { name: /build$/ })).toHaveCount(1);
  await expect(flow).not.toContainText('In-game picture not made yet');
  const options = page.getByRole('region', { name: 'All options' });
  await expect(options.getByRole('article')).toHaveCount(4);
  await expect(options.getByRole('button', { name: 'Start again from Option A' })).toBeVisible();
  await options.getByText('Ask for another option').click();
  await options.getByLabel('What should it be like?').fill('Round minimap');
  await options.getByRole('button', { name: 'Draw another option' }).click();
  await expect(flow.getByText('Working on it')).toBeVisible({ timeout: 25_000 });
  await expect(page.getByRole('button', { name: /^(Views|Rig|Voice)/ })).toHaveCount(0);

  await page.goto('/game/ui');
  await expect(page.getByRole('region', { name: 'Screens' }).getByRole('link', { name: 'Match HUD' })).toHaveAttribute('href', '/production/art/ui/match-hud');
  await expect(page.getByRole('region', { name: 'Screens' }).locator('img')).toHaveAttribute('src', /concept\/character/);
  // It is no unit: the lists of units leave it out, the Flow page has it.
  await page.goto('/production/art');
  await expect(page.getByRole('form', { name: 'New art' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Match HUD' })).toHaveCount(0);
  await page.goto('/production/flow');
  await expect(page.getByRole('article', { name: 'Match HUD' })).toBeVisible();
  await expect(page.getByLabel('Race').getByRole('option', { name: 'ui' })).toHaveCount(0);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/production/art/ui/match-hud');
  await expect(page.getByRole('region', { name: 'All options' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test('the portraits of a hero are approved one by one, and the flow ends (T700)', async ({ page, request, hub }) => {
  await cp(new URL('../../content/art/screen-standard.json', import.meta.url), join(hub.content, 'art/screen-standard.json'));
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await page.request.post('/api/art', { data: { race: 'dwarves', unit: 'hero-portraits', name: 'Dwarf faces', kind: 'screen' } });
  for (const letter of 'ab') {
    expect((await request.post('/api/art/dwarves/hero-portraits/concept/option-' + letter + '/files?name=face.png',
      { headers: { 'Content-Type': 'application/octet-stream' }, data: png() })).status()).toBe(201);
  }
  await page.goto('/production/flow');
  await expect(page.getByRole('region', { name: 'Needs you' }).getByRole('article', { name: 'Dwarf faces' })).toContainText('Approve the portraits');
  await page.goto('/production/art/dwarves/hero-portraits');
  const flow = page.getByRole('region', { name: 'Flow' });
  await expect(flow.getByRole('button', { name: /^Approve/ })).toHaveCount(2);
  await flow.getByRole('button', { name: /^Approve/ }).first().click();
  await expect(flow.getByRole('button', { name: /^Approve/ })).toHaveCount(1);
  await flow.getByRole('button', { name: /^Approve/ }).click();
  await expect(flow).toContainText('Finished: every portrait is approved.');
  await page.goto('/production/flow');
  await expect(page.getByRole('region', { name: 'Finished' }).getByRole('article', { name: 'Dwarf faces' })).toBeVisible();
});
