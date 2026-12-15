import { cp } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test('HUD wireframe focuses a record and saves feedback against the element', async ({ page, request, hub }) => {
  await cp(new URL('../../content/ui/', import.meta.url), join(hub.feedback, '../ui'), { recursive: true });
  await page.goto('/game/ui');
  await expect(page.locator('main svg')).toHaveAttribute('viewBox', '0 0 960 540');
  await expect(page.locator('main article')).toHaveCount(6);
  await page.locator('svg').getByRole('link', {name:'Minimap'}).click();
  const record = page.locator('#minimap');
  await expect(record).toBeFocused();
  await record.getByRole('button', {name:/Comment/}).click();
  await expect(page.locator('#comment-target')).toHaveText('ui/minimap');
  await page.locator('#comment-form textarea[name=text]').fill('Map note');
  await page.getByRole('button', {name:'Save comment'}).click();
  await expect(page.getByRole('dialog')).toBeHidden();
  expect((await (await request.get('/api/feedback')).json()).find(c => c.text === 'Map note').target.path).toBe('ui/minimap');
});
