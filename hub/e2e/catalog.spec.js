import { mkdir, rm, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'catalog' });
test('race cards connect recruits, trainers and reference records', async ({page,request}) => {
  await page.goto('/races');
  // Twelve reference races plus Common (T092).
  await expect(page.locator('.race-catalog article')).toHaveCount(13);
  await page.locator('main a[href="/races/minotaurs/units"]').click();
  await expect(page.locator('article a[href="/reference/manual/0"]')).toBeVisible();
  await expect(page.locator('main')).toContainText('Trained at');
  await page.getByRole('article').getByText('Eyrie').click();
  await expect(page.locator('h1')).toHaveText('Eyrie');
  await expect(page.locator('main')).toContainText('Trains');
  await page.goto('/races/minotaurs/buildings');
  await expect(page.locator('article a[href="/reference/buildings/BAE0"]')).toBeVisible();
  await page.goto('/races/minotaurs/tech-tree');
  await expect(page.locator('main')).toContainText('Eyrie');
  expect((await (await request.get('/api/validate')).json()).warnings.some(w => w.message.includes('Missing'))).toBe(true);
});

test('a race with an old design draft shows the same page as the others (T619)', async ({ page, hub }) => {
  const folder = join(dirname(hub.feedback), 'races', 'minotaurs');
  await mkdir(folder);
  try {
    await writeFile(join(folder, 'race.json'), JSON.stringify({ draft: true, name: 'Minotaurs', description: 'An old idea.' }));
    await page.goto('/races/minotaurs');
    const main = page.getByRole('main');
    await expect(main.getByRole('heading', { level: 1 })).toHaveText('Minotaurs');
    for (const [name, path] of [['Buildings', 'buildings'], ['Units', 'units'], ['Tech tree', 'tech-tree'], ['Reference', 'reference']]) {
      await expect(main.getByRole('link', { name, exact: true })).toHaveAttribute('href', '/races/minotaurs/' + path);
    }
    // The draft stays at hand, closed, with its comments.
    await expect(main.getByText('An old idea.')).toBeHidden();
    await main.getByText('Design draft', { exact: true }).click();
    await expect(main.getByText('An old idea.')).toBeVisible();

    await page.goto('/races/minotaurs/tech-tree');
    await expect(main.getByRole('link', { name: 'Reference', exact: true })).toBeVisible();
    await expect(main.getByText('Trains', { exact: true }).first()).toBeVisible();
    await expect(page.getByRole('region', { name: 'Tech tree by tier' })).toHaveCount(0);
  } finally {
    await rm(folder, { recursive: true });
  }
});
