import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

async function fitsPhone(page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
    await page.evaluate(() => document.documentElement.clientWidth));
}

test('Heroes shows progression rules and links professions and classes', async ({ page }) => {
  await page.goto('/heroes');
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'Level cap' }).getByText('12', { exact: true })).toBeVisible();
  await expect(main.getByRole('link', { name: 'Pathfinder' })).toHaveAttribute('href', '/heroes/professions/pathfinder');
  await expect(main.getByRole('link', { name: 'Trail Warden' })).toHaveAttribute('href', '/heroes/classes/trail-warden');
  await fitsPhone(page);
});

const heroDetails = [
  ['/heroes/professions/pathfinder', 'Pathfinder', 'Classes', 'Trail Warden', 'link'],
  ['/heroes/classes/trail-warden', 'Trail Warden', 'Abilities by level', 'Trail Mark', 'link'],
  ['/heroes/abilities/trail-mark', 'Trail Mark', 'Effect per level', 'Reveal nearby tracks.'],
  ['/heroes/skills/fieldcraft', 'Fieldcraft', 'Cost', '2'],
  ['/heroes/items/waystone', 'Waystone', 'Multiplayer', 'No'],
];

for (const [url, title, region, value, role] of heroDetails) {
  test(title + ' shows its design data', async ({ page }) => {
    await page.goto(url);
    const main = page.getByRole('main');
    await expect(main.getByRole('heading', { name: title, level: 1 })).toBeVisible();
    const section = main.getByRole('region', { name: region, exact: true });
    await expect(role ? section.getByRole(role, { name: value })
      : section.getByText(value, { exact: false })).toBeVisible();
    await fitsPhone(page);
  });
}
