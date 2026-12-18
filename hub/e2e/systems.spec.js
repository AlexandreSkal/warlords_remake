import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

test('combat embeds its Guide summary and open questions and links to the article', async ({ page }) => {
  await page.goto('/mechanics/combat');
  const notes = page.getByRole('main').getByRole('region', { name: 'Design notes' });
  await expect(notes.getByRole('link', { name: 'Combat positioning' })).toHaveAttribute('href', '/guide/combat-positioning');
  await expect(notes.getByRole('heading', { name: 'Summary', exact: true })).toBeVisible();
  await expect(notes.getByText('Piercing damage rewards positioning.')).toBeVisible();
  await expect(notes.getByText('Should armor depend on facing?')).toBeVisible();
  await expect(notes.getByText('Keep this detail in the Guide.')).toHaveCount(0);
});

test('old systems links open the mechanics pages', async ({ page }) => {
  await page.goto('/systems/combat');
  await expect(page).toHaveURL(/\/mechanics\/combat$/);
  await page.goto('/systems');
  await expect(page).toHaveURL(/\/mechanics$/);
});

test('mechanics index links to combat, economy and progression', async ({ page }) => {
  await page.goto('/mechanics');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Mechanics', level: 1 })).toBeVisible();
  for (const name of ['Combat', 'Economy', 'Progression']) {
    await expect(main.getByRole('link', { name, exact: true })).toHaveAttribute('href', '/mechanics/' + name.toLowerCase());
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

for (const { name, fields } of [
  { name: 'Combat', fields: {
    'Damage types': 'piercing', 'Armor model': 'diminishing', 'Armor curve': '50',
    'Minimum damage': '2', 'Hit chance': '0.7', 'Tag bonuses': 'mounted',
  } },
  { name: 'Economy', fields: {
    Resources: 'crystal', Roles: 'Spell research', 'Mine rules': 'Hold the perimeter', 'Income per minute': '120',
  } },
  { name: 'Progression', fields: {
    'Level cap': '12', 'XP curve': 'growth', 'Death rule': 'Return to the keep',
  } },
]) {
  test(name + ' displays its rules on a phone', async ({ page }) => {
    await page.goto('/mechanics/' + name.toLowerCase());
    const main = page.getByRole('main');
    await expect(main.getByRole('heading', { name, level: 1 })).toBeVisible();
    await expect(main.getByRole('navigation', { name: 'Breadcrumb' }).getByRole('link', { name: 'Mechanics' })).toBeVisible();
    for (const [label, value] of Object.entries(fields)) {
      await expect(main.getByRole('region', { name: label, exact: true })).toContainText(value);
    }
    if (name === 'Combat') {
      await expect(main.getByRole('region', { name: 'WBC2 reference' }))
        .toContainText('Armor is applied after the hit-quality multiplier.');
    }
    if (name === 'Progression') {
      const chart = main.getByRole('region', { name: 'XP thresholds' });
      await expect(chart.getByRole('meter', { name: 'Level 4 XP' })).toHaveAttribute('value', '450');
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
  });
}
