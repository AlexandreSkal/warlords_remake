import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';
import { newArt } from './art-helpers.js';

test('what units share has a page, and a unit says it among its steps (T645)', async ({ page, hub }) => {
  await mkdir(join(hub.content, 'balance/units'), { recursive: true });
  const unit = (id, name, extra = {}) => writeFile(join(hub.content, 'balance/units', id + '.json'), JSON.stringify({ id, name, race: 'rangers', ...extra }));
  await Promise.all([unit('lancer', 'Lancer'), unit('courier', 'Courier'), unit('hawk', 'Hawk', { races: ['rangers', 'clans'] }), unit('cook', 'Cook')]);
  await writeFile(join(hub.content, 'art/shared-parts.json'), JSON.stringify({
    summary: 'Make the common part once.', levels: { base: 'Same mesh', motion: 'Same bones and clips' }, rules: ['The shared part is made bare.'],
    groups: [{ id: 'horse', name: 'Horse', summary: 'One bare horse.', base: { art: 'rangers/lancer', slot: 'model/horse' }, open: 'Which horse is the base.',
      uses: [{ unit: 'lancer', how: 'base', own: 'grey coat' }, { unit: 'courier', how: 'motion', own: 'a pony' }] }],
  }));
  await newArt(page, 'lancer', 'Lancer');

  await page.goto('/production/shared-parts');
  await expect(page.getByRole('heading', { level: 1, name: 'Shared parts' })).toBeVisible();
  await expect(page.getByRole('navigation').getByRole('link', { name: 'Shared parts' })).toHaveAttribute('aria-current', 'page');
  const horse = page.getByRole('region', { name: 'Horse' });
  await expect(horse).toContainText('Not made yet');
  await expect(horse).toContainText('Owner decision open. Which horse is the base.');
  await expect(horse.getByRole('row', { name: /Courier/ })).toContainText('Same bones and clips');
  await expect(horse.getByRole('row', { name: /Lancer/ }).getByRole('link', { name: 'Lancer' })).toHaveAttribute('href', '/production/art/rangers/lancer');
  await expect(page.getByRole('region', { name: 'Same unit in several civilizations' }).getByRole('row', { name: /Hawk/ })).toContainText('Rangers, Clans');
  await expect(page.getByRole('region', { name: 'A model of its own' })).toContainText('Cook');

  await page.goto('/production/art/rangers/lancer');
  const steps = page.getByRole('region', { name: 'Art steps' });
  if (await steps.getByRole('button', { name: /Art steps/ }).getAttribute('aria-expanded') === 'false') await steps.getByRole('button', { name: /Art steps/ }).click();
  await expect(steps).toContainText('Horse: same mesh. One bare horse.');
  await expect(steps.getByRole('link', { name: 'What units share' })).toHaveAttribute('href', '/production/shared-parts');
});
