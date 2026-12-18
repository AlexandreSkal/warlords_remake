import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ editableContent: true });
test.describe.configure({ mode: 'serial' });

test('edit a balance value, save it and see it in Pending changes', async ({ page, hub }) => {
  await page.goto('/balance');
  await page.getByRole('link', { name: 'Edit Knight' }).click();
  await expect(page).toHaveURL(/\/edit\/balance\/units\/knight$/);
  const form = page.getByRole('region', { name: 'Edit file' });
  const hits = form.getByLabel('Hits *');
  await expect(hits).toHaveValue('150');

  await hits.fill('-5');
  await expect(hits).toHaveAttribute('aria-invalid', 'true');
  await expect(form.getByText('Expected a number of at least 0')).toBeVisible();
  await form.getByRole('button', { name: 'Save' }).click();
  await expect(form.getByRole('status')).toHaveText('Not saved. Fix the problems first.');

  await hits.fill('140');
  await expect(hits).not.toHaveAttribute('aria-invalid');
  await form.getByRole('button', { name: 'Save' }).click();
  await expect(form.getByRole('status')).toContainText('Saved.');
  const saved = JSON.parse(await readFile(join(hub.content, 'balance/units/knight.json'), 'utf8'));
  expect(saved.stats.hits).toBe(140);
  expect(saved.rules).toEqual([{ mechanic: 'morale-aura', params: { radius: 4 } }]);

  await page.getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: 'Pending changes' }).click();
  await expect(page).toHaveURL(/\/production\/changes$/);
  const changed = page.getByRole('list', { name: 'Changed files' });
  await expect(changed.getByText('balance/units/knight.json', { exact: true })).toBeVisible();
  await changed.getByText('balance/units/knight.json', { exact: true }).click();
  await expect(changed.locator('.diff-removed', { hasText: '"hits": 150' })).toBeVisible();
  await expect(changed.locator('.diff-added', { hasText: '"hits": 140' })).toBeVisible();
});

test('a save after the file changed on disk keeps the draft and reports the conflict', async ({ page, hub }) => {
  await page.goto('/edit/mechanics/conversion');
  const form = page.getByRole('region', { name: 'Edit file' });
  await form.getByLabel('Status *').selectOption('accepted');
  const file = join(hub.content, 'mechanics/conversion.json');
  const agentEdit = JSON.parse(await readFile(file, 'utf8'));
  agentEdit.name = 'Conversion by agent';
  await writeFile(file, JSON.stringify(agentEdit, null, 2) + '\n');

  await form.getByRole('button', { name: 'Save' }).click();
  await expect(form.getByRole('status')).toContainText('changed on disk');
  await expect(form.getByLabel('Status *')).toHaveValue('accepted');
  expect(JSON.parse(await readFile(file, 'utf8'))).toEqual(agentEdit);

  await form.getByRole('button', { name: /Load latest version/ }).click();
  await expect(form.getByLabel('Name *')).toHaveValue('Conversion by agent');
  await expect(form.getByLabel('Status *')).toHaveValue('proposed');
});

test('the mechanics catalog links to its files and the form fits a phone screen', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/mechanics');
  await page.getByRole('region', { name: 'Mechanic catalog' }).getByRole('link', { name: /^Conversion/ }).click();
  await page.getByRole('link', { name: 'Edit this mechanic' }).click();
  await expect(page.getByRole('region', { name: 'Edit file' }).getByLabel('Summary *')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});
