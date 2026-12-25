import { mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';
import { png } from './art-helpers.js';

test.use({ referenceFixture: 'catalog' });

const race = { format: 'warlords-race-style', version: 1, race: 'minotaurs', name: 'Minotaurs', summary: 'Herd people.', basis: 'A test.',
  body: [{ name: 'Height', value: '2 m' }], palette: [{ name: 'Red', hex: '#aa3311', use: 'Cloth' }], rules: [{ name: 'Avoid', text: 'Chrome.' }],
  buildingStyles: [{ id: 'wbc2', name: 'Original (WBC2)', summary: 'Rough clay.' }, { id: 'granite-iron', name: 'Granite and Iron', summary: 'Cut stone.' }] };

test.beforeEach(async ({ hub, request }) => {
  await mkdir(join(hub.content, 'art/minotaurs'), { recursive: true });
  await writeFile(join(hub.content, 'art/minotaurs/style.json'), JSON.stringify(race));
  const add = async (unit, name, unitId, style) => {
    await request.post('/api/art', { data: { race: 'minotaurs', unit, name, unitId, kind: 'building', style } });
    await request.post('/api/art/minotaurs/' + unit + '/concept/character/files?name=sheet.png', { headers: { 'Content-Type': 'application/octet-stream' }, data: png() });
    await request.post('/api/art/minotaurs/' + unit + '/concept/character/approve', { data: { version: 'v001' } });
  };
  await add('ziggurat', 'Ziggurat', 'bkh0', 'granite-iron');
  await add('eyrie', 'Eyrie', 'bae0', 'wbc2');
});
// Other files share this Hub.
test.afterEach(({ hub }) => rm(join(hub.content, 'art/minotaurs'), { recursive: true, force: true }));

const picker = page => page.getByLabel('Building style');

test('the list keeps units and the buildings of the chosen style, and remembers it', async ({ page }) => {
  await page.goto('/production/art');
  const table = page.getByRole('table', { name: 'Unit art' });
  await expect(picker(page)).toHaveValue('');
  await expect(table.getByRole('row', { name: /Ziggurat/ })).toContainText('Granite and Iron');
  await expect(table.getByRole('row', { name: /Eyrie/ })).toContainText('Original (WBC2)');
  await picker(page).selectOption({ label: 'Original (WBC2)' });
  await expect(page.getByText('Rough clay.')).toBeVisible();
  await expect(table.getByRole('row', { name: /Ziggurat/ })).toContainText('Not made in this style yet');
  await expect(table.getByRole('row', { name: /Scout/ })).toBeVisible();
  await page.reload();
  await expect(picker(page)).toHaveValue('wbc2');
  await picker(page).selectOption({ label: 'Granite and Iron' });
  await expect(table.getByRole('row', { name: /Eyrie/ })).toContainText('Not made in this style yet');
});

test('a building starts in another style from its art page, and the dropdown goes back', async ({ page, request, hub }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await page.goto('/production/art/minotaurs/ziggurat');
  await expect(picker(page)).toHaveValue('granite-iron');
  await picker(page).selectOption({ label: 'Original (WBC2) (not made yet)' });
  await expect(page.getByRole('heading', { name: 'Not made in this style yet' })).toBeVisible();
  await page.getByRole('button', { name: 'Create three concepts' }).click();
  await expect(page).toHaveURL(/\/production\/art\/minotaurs\/ziggurat-wbc2$/);
  await expect(picker(page)).toHaveValue('wbc2');
  expect(await (await request.get('/api/art/minotaurs/ziggurat-wbc2')).json()).toMatchObject({ name: 'Ziggurat', unitId: 'bkh0', kind: 'building', style: 'wbc2' });
  const calls = (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8')).trim().split('\n').map(line => JSON.parse(line));
  expect(calls.filter(args => args[1] === 'launch').at(-1).join(' ')).toContain('Rough clay.');
  await picker(page).selectOption({ label: 'Granite and Iron' });
  await expect(page).toHaveURL(/\/minotaurs\/ziggurat$/);
  await expect(picker(page)).toHaveValue('granite-iron');
  await page.goto('/production/art/minotaurs/ziggurat?style=wbc2');
  await expect(page).toHaveURL(/\/ziggurat-wbc2$/);
  await page.goto('/production/flow');
  await expect(page.getByRole('article', { name: 'Ziggurat · Original (WBC2)' })).toBeVisible();
  await expect(page.getByRole('article', { name: 'Ziggurat · Granite and Iron' })).toBeVisible();
});

test('the Buildings page and the page of a building follow the style', async ({ page }) => {
  await page.goto('/races/minotaurs/buildings');
  const card = name => page.getByRole('article').filter({ has: page.getByRole('heading', { name, exact: true }) });
  await expect(card('Ziggurat').getByRole('link', { name: 'Our art · Granite and Iron' })).toHaveAttribute('href', '/production/art/minotaurs/ziggurat');
  await picker(page).selectOption({ label: 'Original (WBC2)' });
  await expect(card('Ziggurat')).toContainText('No art in this style yet.');
  await expect(card('Eyrie').getByRole('link', { name: 'Our art · Original (WBC2)' })).toBeVisible();

  await page.goto('/races/minotaurs/buildings/bkh0');
  await expect(picker(page)).toHaveValue('wbc2');
  const panel = page.getByRole('region', { name: 'Art pipeline' });
  await expect(panel).toContainText('No art in the style Original (WBC2) yet.');
  await expect(panel.getByRole('button', { name: 'Create three concepts' })).toBeVisible();
  await picker(page).selectOption({ label: 'Granite and Iron' });
  await expect(panel.getByRole('link', { name: 'Open the art pipeline' })).toHaveAttribute('href', '/production/art/minotaurs/ziggurat');
});

test('a race without styles and a unit have no dropdown', async ({ page }) => {
  await page.goto('/races/common/buildings');
  await expect(page.getByRole('heading', { name: 'Mines', exact: true })).toBeVisible();
  await expect(picker(page)).toHaveCount(0);
  await page.goto('/production/art/rangers/scout');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect(picker(page)).toHaveCount(0);
});
