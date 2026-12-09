import { expect, test } from './hub-fixture.js';

test('a sound panel can retry while the reference record stays visible', async ({ page }) => {
  let fail = true;
  await page.route('**/api/reference/sounds?*', route => fail
    ? route.fulfill({ status: 500, json: { error: 'Failed' } })
    : route.continue());
  await page.goto('/reference/buildings/0');
  const main = page.getByRole('main');
  const sounds = main.getByRole('region', { name: 'Sounds' });
  await expect(sounds.getByRole('status')).toHaveText('Could not load sounds.');
  await expect(main.getByRole('heading', { name: 'Code', exact: true })).toBeVisible();
  fail = false;
  await sounds.getByRole('button', { name: 'Retry' }).click();
  await expect(sounds.getByRole('button', { name: 'Play Selection sound' })).toBeVisible();
});

test('a direct visit to a new page shows its empty state and focuses its title', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  const response = await page.goto('/races/rangers/buildings/hall');
  expect(response.status()).toBe(200);
  const main = page.getByRole('main');
  const title = main.getByRole('heading', { level: 1, name: 'Building', exact: true });
  await expect(title).toBeFocused();
  await expect(main.getByRole('region', { name: 'Empty state' })
    .getByRole('heading', { name: 'No building data yet.' })).toBeVisible();
  const breadcrumb = main.getByRole('navigation', { name: 'Breadcrumb' });
  await expect(breadcrumb.getByRole('link', { name: 'Races' })).toHaveAttribute('href', '/races');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('the skip link moves keyboard focus to the main landmark', async ({ page }) => {
  await page.goto('/');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Warlords Hub', exact: true })).toBeFocused();
  await page.reload();
  const skip = page.getByRole('link', { name: 'Skip to main content' });
  await skip.focus();
  await page.keyboard.press('Enter');
  await expect(main).toBeFocused();
});

const newPages = [
  ['/design/vision', 'Vision'],
  ['/design/decisions', 'Decisions'],
  ['/design/decisions/resources', 'Decisions'],
  ['/races', 'Races'],
  ['/races/rangers', 'Race'],
  ['/races/rangers/units/scout', 'Unit'],
  ['/races/rangers/buildings/hall', 'Building'],
  ['/races/rangers/tech-tree', 'Tech tree'],
  ['/races/rangers/hero', 'Race hero'],
  ['/heroes', 'Heroes'],
  ['/heroes/professions/warrior', 'Profession'],
  ['/heroes/classes/warden', 'Hero class'],
  ['/heroes/abilities/rally', 'Ability'],
  ['/heroes/skills/leadership', 'Skill'],
  ['/heroes/items/compass', 'Item'],
  ['/magic', 'Magic'],
  ['/magic/air', 'School'],
  ['/magic/air/spells/gust', 'Spell'],
  ['/world', 'World'],
  ['/world/frontier', 'World'],
  ['/world/maps/valley', 'Map'],
  ['/world/frontier/maps/valley', 'Map'],
  ['/world/campaign', 'World map'],
  ['/world/neutral', 'Neutrals'],
  ['/world/neutral/units/wolf', 'Neutrals'],
  ['/world/neutral/objects/mine', 'Neutrals'],
  ['/systems', 'Systems'],
  ['/systems/economy', 'System'],
  ['/systems/combat', 'System'],
  ['/systems/progression', 'System'],
  ['/production', 'Production'],
  ['/production/tasks', 'Tasks'],
  ['/production/tasks/T101', 'Tasks'],
  ['/production/feedback', 'Feedback inbox'],
  ['/production/playtests', 'Playtests'],
  ['/production/playtests/skirmish', 'Playtests'],
  ['/production/assets', 'Assets'],
  ['/guide', 'Design guide'],
  ['/guide/patrol', 'Design guide'],
  ['/reference/units/SCTR', 'Reference record'],
  ['/reference/spells/air/7', 'Reference record'],
];

test('new pages fit a 360 by 640 viewport', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  for (const [url, title] of newPages) {
    await test.step(url, async () => {
      await page.goto(url);
      const main = page.getByRole('main');
      await expect(main.getByRole('heading', { name: title, level: 1, exact: true })).toBeVisible();
      await expect(main.getByRole('region', { name: 'Empty state' })).toBeVisible();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
    });
  }
});
