import { readFile, readdir, symlink, unlink } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const path = 'races/rangers/units/scout/unit.json';
const endpoint = '/api/comparisons?path=' + encodeURIComponent(path);

test('pairing API rejects invalid entity paths, request bodies and methods', async ({ request }) => {
  for (const invalid of ['../AGENTS.md', '/etc/passwd', 'races/rangers/units/missing/unit.json',
    path.replaceAll('/', '\\')]) {
    expect((await request.post('/api/comparisons', { data: { path: invalid, add: 'units:URES' } })).status()).toBe(400);
  }
  expect((await request.post('/api/comparisons', {
    headers: { 'Content-Type': 'text/plain' }, data: JSON.stringify({ path, add: 'units:URES' }),
  })).status()).toBe(415);
  expect((await request.post('/api/comparisons', { form: { path, add: 'units:URES' } })).status()).toBe(415);
  expect((await request.post('/api/comparisons', { data: { path, add: 'x'.repeat(32_769) } })).status()).toBe(413);
  for (const method of ['PUT', 'DELETE']) {
    expect((await request.fetch(endpoint, { method, data: { path, add: 'units:URES' } })).status()).toBe(404);
  }
  expect((await request.post('/api/comparisons', {
    data: { path: 'heroes/classes/trail-warden/class.json', add: 'hero-classes:trail-warden' },
  })).status()).toBe(400);
});

test('pairing API rejects an entity reached through a symlink', async ({ request, hub }) => {
  test.skip(process.platform === 'win32', 'Windows may require privileges to create symlinks');
  const content = dirname(hub.feedback);
  const linkedPath = 'races/rangers/units/linked/unit.json';
  const directory = join(content, 'races/rangers/units/linked');
  await symlink(join(content, 'races/rangers/units/scout'), directory, 'dir');
  try {
    expect(await readFile(join(content, linkedPath), 'utf8')).toContain('Scout');
    expect((await request.post('/api/comparisons', { data: { path: linkedPath, add: 'units:URES' } })).status()).toBe(400);
  } finally {
    await unlink(directory);
  }
});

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
  expect(pairs).toEqual(['units:ACMS', 'units:ASBL', 'units:URES']);
  const store = join(dirname(content), 'reverse-engineering', 'comparisons.json');
  expect(await readFile(store, 'utf8')).toBe(JSON.stringify({
    [path]: ['units:ACMS', 'units:ASBL', 'units:URES'],
    'races/rangers/units/sentinel/unit.json': ['units:REMOVED'],
  }, null, 2) + '\n');
  for (const remove of pairs) {
    expect((await request.post('/api/comparisons', { data: { path, remove } })).status()).toBe(200);
  }
  expect(await snapshot()).toEqual(before);
});

test('a unit comparison survives reload with a neutral numeric delta', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/races/rangers/units/scout');
  const panel = page.getByRole('region', { name: 'WBC2 reference' });
  await expect(panel.getByRole('combobox', { name: 'Reference record' })).toBeVisible();
  await expect(panel).not.toContainText('null');
  await panel.getByRole('combobox', { name: 'Reference record' }).selectOption('units:URES');
  await panel.getByRole('button', { name: 'Save pairing' }).click();
  await expect(panel.getByRole('row', { name: 'Hits 10 14 −4' })).toBeVisible();
  await expect(panel).not.toContainText('null');
  await expect(panel.getByRole('link', { name: 'Moss Sentinel (URES)' })).toBeFocused();
  const comparison = panel.getByRole('region', { name: 'Comparison with Moss Sentinel (URES)' });
  await expect(comparison.getByRole('table')).toHaveAccessibleName('');
  await expect(panel.getByRole('row', { name: 'Armor fire 2 3 −1' })).toBeVisible();
  await page.reload();
  await expect(panel.getByRole('link', { name: 'Moss Sentinel (URES)' })).toHaveAttribute('href', '/reference/units/URES');
  await expect(panel.getByText('WBC2 balance is not a target')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
  await panel.getByRole('button', { name: 'Remove pairing with Moss Sentinel (URES)' }).click();
  await expect(panel.getByRole('table')).toHaveCount(0);
  await expect(panel.getByRole('combobox', { name: 'Reference record' })).toBeFocused();
});

test('the picker groups and filters stable reference records', async ({ page }) => {
  await page.goto('/races/rangers/units/scout');
  const panel = page.getByRole('region', { name: 'WBC2 reference' });
  const picker = panel.getByRole('combobox', { name: 'Reference record' });
  const options = picker.getByRole('option').filter({ hasNotText: 'Select a reference record' });
  await expect(options).toHaveCount(3);
  expect(await options.evaluateAll(records => records.map(option => [
    option.parentElement.tagName, option.parentElement.label, option.textContent,
  ]))).toEqual([
    ['OPTGROUP', 'Dwarves, Humans', 'Ballista (ASBL)'],
    ['OPTGROUP', 'Rangers', 'Moss Sentinel (URES)'],
    ['OPTGROUP', 'Unassigned', 'Meadow Strider (ACMS)'],
  ]);
  for (const option of await options.all()) {
    await expect(option).toHaveAttribute('value', /^units:(?!\d+$).+/);
  }
  const filter = panel.getByRole('searchbox', { name: 'Filter reference records' });
  await filter.fill('mOsS');
  await expect(options).toHaveText(['Moss Sentinel (URES)']);
  await filter.fill('dwarves');
  await expect(options).toHaveText(['Ballista (ASBL)']);
  await filter.clear();
  await expect(options).toHaveCount(3);
});

test('a non-JSON save failure reports the HTTP status and keeps the picker usable', async ({ page }) => {
  await page.route('**/api/comparisons', async route => {
    if (route.request().method() !== 'POST') return route.continue();
    await route.fulfill({ status: 500, contentType: 'text/plain', body: 'Server error' });
  });
  await page.goto('/races/rangers/units/scout');
  const panel = page.getByRole('region', { name: 'WBC2 reference' });
  const picker = panel.getByRole('combobox', { name: 'Reference record' });
  const save = panel.getByRole('button', { name: 'Save pairing' });
  await picker.selectOption('units:URES');
  await save.click();
  await expect(panel.getByRole('status')).toHaveText('Could not save pairing. Internal Server Error');
  await expect(picker).toHaveValue('units:URES');
  await expect(save).toBeFocused();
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
  await expect(panel).not.toContainText('null');
  await panel.getByRole('button', { name: 'Remove pairing with units:REMOVED' }).click();
  await expect(panel.getByText('Paired record not found after re-extraction')).toHaveCount(0);
  await expect(panel.getByRole('combobox', { name: 'Reference record' })).toBeFocused();
});
