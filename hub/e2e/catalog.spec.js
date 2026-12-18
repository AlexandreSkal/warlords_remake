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
