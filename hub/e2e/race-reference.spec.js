import { mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';
import { png } from './art-helpers.js';

const folder = hub => join(hub.content, 'art/minotaurs');
test.beforeEach(({ hub }) => mkdir(folder(hub), { recursive: true }));
test.afterEach(async ({ hub }) => {
  await rm(folder(hub), { recursive: true, force: true });
  await rm(join(hub.media, 'references'), { recursive: true, force: true });
});

test('the owner writes, approves and changes the base prompt of a race', async ({ page, hub }) => {
  await page.goto('/races/minotaurs');
  await page.locator('main').getByRole('link', { name: 'Reference', exact: true }).click();
  await expect(page).toHaveURL(/\/races\/minotaurs\/reference$/);
  const text = page.getByRole('region', { name: 'Base prompt' });
  await expect(text).toContainText('Not written yet');
  await expect(page.getByRole('button', { name: 'Approve the prompt' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.getByLabel('Who they are').fill('Herd people.');
  await page.getByLabel('Base prompt').last().fill('A real bull head.');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(text).toContainText('Waits for you');
  await page.getByRole('button', { name: 'Approve the prompt' }).click();
  await expect(text).toContainText('Approved');
  await page.reload();
  await expect(text).toContainText('Approved');
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.locator('#reference-prompt').fill('A real bull head and wide horns.');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(text).toContainText('Waits for you');
  expect(JSON.parse(await readFile(join(folder(hub), 'reference.json'), 'utf8')).background).toBe('Herd people.');
});

test('a text changed by somebody else is not lost', async ({ page, request }) => {
  await page.goto('/races/minotaurs/reference');
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.locator('#reference-prompt').fill('Mine.');
  await request.post('/api/race-reference/minotaurs/text', { data: { background: '', prompt: 'Theirs.', hash: null } });
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByRole('status')).toContainText('changed meanwhile');
  await expect(page.locator('#reference-prompt')).toHaveValue('Mine.');
});

test('a picture of another game joins the board, and a wrong file says why', async ({ page, hub }) => {
  await page.goto('/races/minotaurs/reference');
  await page.getByText('Add a picture').click();
  const add = async (name, buffer) => {
    await page.getByLabel('Picture (PNG').setInputFiles({ name: 'x.png', mimeType: 'image/png', buffer });
    await page.getByLabel('Game, film or source').fill('Another game');
    await page.getByLabel('Name', { exact: true }).fill(name);
    await page.getByLabel('What to take from it').fill('The horns');
    await page.getByRole('button', { name: 'Add', exact: true }).click();
  };
  await add('Not a picture', Buffer.from('hello'));
  await expect(page.getByRole('status')).toContainText('PNG, JPEG or WebP');
  await add('Bull guard', png());
  const group = page.getByRole('region', { name: 'Another game' });
  await expect(group).toContainText('The horns');
  await expect.poll(() => group.getByRole('img', { name: 'Bull guard' }).evaluate(image => image.naturalWidth)).toBeGreaterThan(0);

  const file = join(folder(hub), 'reference.json');
  const board = JSON.parse(await readFile(file, 'utf8'));
  board.images.push({ id: 'gone', group: 'WBC2', name: 'Gone', file: 'extracted/none.png', take: '' });
  board.proofs.push({ id: 'proof-man', name: 'Man', file: board.images[0].file, prompt: 'old' });
  await writeFile(file, JSON.stringify(board));
  await page.reload();
  await expect(page.getByRole('region', { name: 'WBC2' })).toContainText('Not on this machine');
  await expect(page.getByRole('region', { name: 'Proofs' })).toContainText('older prompt');
});
