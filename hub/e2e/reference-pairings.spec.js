import { readFile, readdir } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const path = 'races/rangers/units/scout/unit.json';
const endpoint = '/api/comparisons?path=' + encodeURIComponent(path);

test('pairing API persists a stable key outside content', async ({ request, hub }) => {
  const content = dirname(hub.feedback);
  const snapshot = async () => {
    const files = (await readdir(content, { recursive: true, withFileTypes: true }))
      .filter(entry => entry.isFile()).map(entry => join(entry.parentPath, entry.name)).sort();
    return Promise.all(files.map(async file => [file, await readFile(file)]));
  };
  const before = await snapshot();
  const saved = await request.post('/api/comparisons', { data: { path, add: 'units:URES' } });
  expect(saved.status()).toBe(200);
  expect(await (await request.get(endpoint)).json()).toEqual(['units:URES']);
  expect(await snapshot()).toEqual(before);
  for (const add of ['units:0', 'units:missing', 'buildings:BRC1']) {
    expect((await request.post('/api/comparisons', { data: { path, add } })).status()).toBe(400);
  }
  const concurrent = await Promise.all(['units:ACMS', 'units:ASBL'].map(add =>
    request.post('/api/comparisons', { data: { path, add } })));
  expect(concurrent.map(response => response.status())).toEqual([200, 200]);
  const pairs = await (await request.get(endpoint)).json();
  expect(pairs.slice().sort()).toEqual(['units:ACMS', 'units:ASBL', 'units:URES']);
  for (const remove of pairs) {
    expect((await request.post('/api/comparisons', { data: { path, remove } })).status()).toBe(200);
  }
  expect(await snapshot()).toEqual(before);
});

test('a unit comparison survives reload with a neutral numeric delta', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/races/rangers/units/scout');
  const panel = page.getByRole('region', { name: 'WBC2 reference' });
  await panel.getByRole('combobox', { name: 'Reference record' }).selectOption('units:URES');
  await panel.getByRole('button', { name: 'Save pairing' }).click();
  await expect(panel.getByRole('row', { name: 'Hits 10 14 −4' })).toBeVisible();
  await expect(panel.getByRole('row', { name: 'Armor fire 2 3 −1' })).toBeVisible();
  await page.reload();
  await expect(panel.getByRole('link', { name: 'Moss Sentinel (URES)' })).toHaveAttribute('href', '/reference/units/URES');
  await expect(panel.getByText('WBC2 balance is not a target')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
  await panel.getByRole('button', { name: 'Remove pairing with Moss Sentinel (URES)' }).click();
  await expect(panel.getByRole('table')).toHaveCount(0);
});

test('a paired building compares the selected Warlords level', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/races/rangers/buildings/hall?level=2');
  const panel = page.getByRole('region', { name: 'WBC2 reference' });
  await panel.getByRole('combobox', { name: 'Reference record' }).selectOption('buildings:BRC1');
  await panel.getByRole('button', { name: 'Save pairing' }).click();
  await expect(panel.getByRole('row', { name: 'Cost gold 45 30 +15' })).toBeVisible();
  await page.getByRole('tab', { name: 'Level 1' }).click();
  await expect(panel.getByRole('row', { name: 'Cost gold 20 30 −10' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('an orphaned pairing is visible and removable after re-extraction', async ({ page }) => {
  await page.goto('/races/rangers/units/sentinel');
  const panel = page.getByRole('region', { name: 'WBC2 reference' });
  await expect(panel.getByText('Paired record not found after re-extraction')).toBeVisible();
  await panel.getByRole('button', { name: 'Remove pairing with units:REMOVED' }).click();
  await expect(panel.getByText('Paired record not found after re-extraction')).toHaveCount(0);
});
