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

test('Hero items shows every item in its place, with its picture', async ({ page }) => {
  await page.goto('/heroes');
  await page.getByRole('main').getByRole('link', { name: 'All items by slot' }).click();
  await expect(page).toHaveURL('/heroes/items');
  const group = page.getByRole('main').getByRole('region', { name: 'Without a slot (1)' });
  await expect(group.getByRole('link', { name: 'Waystone' })).toHaveAttribute('href', '/heroes/items/waystone');
  await expect(group.locator('img')).toHaveAttribute('src', '/model-assets/heroes/items/waystone/picture.jpg');
  await fitsPhone(page);
});

const heroDetails = [
  ['/heroes/professions/pathfinder', 'Pathfinder', 'Classes', 'Trail Warden', 'link'],
  ['/heroes/classes/trail-warden', 'Trail Warden', 'Abilities by level', 'Trail Mark', 'link'],
  ['/heroes/abilities/trail-mark', 'Trail Mark', 'Effect per level', 'Reveal nearby tracks.'],
  ['/heroes/skills/fieldcraft', 'Fieldcraft', 'Cost', '2'],
  ['/heroes/items/waystone', 'Waystone', 'Multiplayer', 'No'],
];

test('Magic shows casting rules and links to schools', async ({ page }) => {
  await page.goto('/magic');
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'Mana', exact: true })
    .getByText('Regenerates at camp.')).toBeVisible();
  await expect(main.getByRole('link', { name: 'Mist' })).toHaveAttribute('href', '/magic/mist');
  await fitsPhone(page);
});

test('School lists mastery levels and links to spells', async ({ page }) => {
  await page.goto('/magic/mist');
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'Mastery levels' }).getByText('2')).toBeVisible();
  await expect(main.getByRole('link', { name: 'Veil' })).toHaveAttribute('href', '/magic/mist/spells/veil');
  await expect(main.getByRole('region', { name: 'Changes' }).getByText('No recorded changes.')).toBeVisible();
  await fitsPhone(page);
});

test('Spell shows its target, mastery effects, VFX and reference', async ({ page }) => {
  await page.goto('/magic/mist/spells/veil');
  const main = page.getByRole('main');
  await expect(main.getByRole('region', { name: 'Target', exact: true }).getByText('Allied unit')).toBeVisible();
  const effects = main.getByRole('region', { name: 'Effect per mastery' });
  await expect(effects.getByRole('row', { name: '1 4 1.5' })).toBeVisible();
  await expect(main.getByRole('region', { name: 'VFX' }).getByText('veil.glb')).toBeVisible();
  await expect(main.getByRole('region', { name: 'WBC2 reference' }).getByRole('link', { name: 'Browse Spells' }))
    .toHaveAttribute('href', '/reference/spells');
  await expect(main.getByRole('region', { name: 'Changes' }).getByText('No recorded changes.')).toBeVisible();
  await fitsPhone(page);
});

test('Race hero shows base stats, race abilities and model animation status', async ({ page }) => {
  await page.goto('/races/rangers/hero');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Ranger Champion', level: 1 })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Changes' }).getByText('No recorded changes.')).toBeVisible();
  await expect(main.getByRole('region', { name: 'Base stats' }).getByText('24')).toBeVisible();
  await expect(main.getByRole('region', { name: 'Race abilities' }).getByRole('link', { name: 'Trail Mark' }))
    .toHaveAttribute('href', '/heroes/abilities/trail-mark');
  const model = main.getByRole('region', { name: 'Model', exact: true });
  await model.scrollIntoViewIfNeeded();
  await expect(model.getByText('1 triangle', { exact: true })).toBeVisible();
  await expect(model.getByText('missing: victory', { exact: true })).toBeVisible();
  await fitsPhone(page);
});

test('Missing hero and spell records identify the design file and task', async ({ page }) => {
  for (const [url, path] of [
    ['/heroes/abilities/unknown', 'content/heroes/abilities/unknown.json'],
    ['/races/unknown/hero', 'content/races/unknown/hero.json'],
    ['/magic/mist/spells/unknown', 'content/magic/mist/spells/unknown/spell.json'],
  ]) {
    await page.goto(url);
    const state = page.getByRole('main').getByRole('region', { name: 'Empty state' });
    await expect(state.getByText(path, { exact: true })).toBeVisible();
    await expect(state.getByRole('link', { name: 'T020', exact: true }))
      .toHaveAttribute('href', '/production/tasks/T020');
    await fitsPhone(page);
  }
});

for (const [url, title, region, value, role] of heroDetails) {
  test(title + ' shows its design data', async ({ page }) => {
    await page.goto(url);
    const main = page.getByRole('main');
    await expect(main.getByRole('heading', { name: title, level: 1 })).toBeVisible();
    await expect(main.getByRole('region', { name: 'Changes' }).getByText('No recorded changes.')).toBeVisible();
    const section = main.getByRole('region', { name: region, exact: true });
    await expect(role ? section.getByRole(role, { name: value })
      : section.getByText(value, { exact: false })).toBeVisible();
    await fitsPhone(page);
  });
}
