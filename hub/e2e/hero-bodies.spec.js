import { mkdir, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';
import { png } from './art-helpers.js';

const race = { format: 'warlords-race-style', version: 1, race: 'minotaurs', name: 'Minotaurs', summary: 'Herd people.', basis: 'A test.',
  body: [{ name: 'Height', value: '2 m' }], palette: [{ name: 'Red', hex: '#aa3311', use: 'Cloth' }], rules: [{ name: 'Avoid', text: 'Chrome.' }],
  heroBodies: [
    { id: 'bull', name: 'Bull', summary: 'Broad horns.', art: 'hero-bull', portraits: ['option-a'] },
    { id: 'cow', name: 'Cow', summary: 'Long mane.', art: 'hero-cow', portraits: ['option-b'] },
    { id: 'calf', name: 'Calf', summary: 'Small and quick.', art: 'hero-calf', portraits: [] }] };

test.beforeEach(async ({ hub, request }) => {
  await mkdir(join(hub.content, 'art/minotaurs'), { recursive: true });
  await writeFile(join(hub.content, 'art/minotaurs/style.json'), JSON.stringify(race));
  for (const [unit, name] of [['hero-bull', 'Bull Hero'], ['hero-cow', 'Cow Hero'], ['hero-portraits', 'Portraits']]) {
    await request.post('/api/art', { data: { race: 'minotaurs', unit, name } });
  }
  for (const [slot, title] of [['option-a', 'Old Bull'], ['option-b', 'Wise Cow']]) {
    await request.post('/api/art/minotaurs/hero-portraits/concept/' + slot + '/files?' + new URLSearchParams({ name: 'portrait.png', title }),
      { headers: { 'Content-Type': 'application/octet-stream' }, data: png() });
  }
});
test.afterEach(({ hub }) => rm(join(hub.content, 'art/minotaurs'), { recursive: true, force: true }));

test('the page of a hero body shows its portraits and goes to the other bodies', async ({ page }) => {
  await page.goto('/production/art/minotaurs/hero-bull');
  const picker = page.getByLabel('Hero body');
  await expect(picker).toHaveValue('bull');
  await expect(page.getByText('Broad horns.')).toBeVisible();
  const portraits = page.getByRole('list', { name: 'Portraits' });
  await expect(portraits.getByRole('listitem')).toHaveCount(1);
  await expect(picker.getByRole('option', { name: 'Calf (not made yet)' })).toBeDisabled();
  await picker.selectOption({ label: 'Cow' });
  await expect(page).toHaveURL(/\/minotaurs\/hero-cow$/);
  await expect(page.getByLabel('Hero body')).toHaveValue('cow');
  await expect(portraits.getByRole('link', { name: 'Wise Cow' })).toBeVisible();
  await expect(portraits.getByRole('listitem')).toHaveCount(1);
});

test('the art of another unit has no hero body', async ({ page }) => {
  await page.goto('/production/art/minotaurs/hero-portraits');
  await expect(page.getByRole('heading', { name: /Portraits/ }).first()).toBeVisible();
  await expect(page.getByLabel('Hero body')).toHaveCount(0);
});
