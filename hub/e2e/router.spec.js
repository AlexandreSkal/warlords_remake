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
  await expect(sounds).toBeFocused();
});

test('a direct visit to a new page shows its empty state with a comment control', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  const response = await page.goto('/races/rangers/buildings/unrecorded');
  expect(response.status()).toBe(200);
  const main = page.getByRole('main');
  const title = main.getByRole('heading', { level: 1, name: 'Building', exact: true });
  await expect(title).toBeVisible();
  await expect(main.getByRole('button', { name: 'Comment on Building' })).toBeVisible();
  await expect(main.getByRole('region', { name: 'Empty state' })
    .getByRole('heading', { name: 'No building data yet.' })).toBeVisible();
  const breadcrumb = main.getByRole('navigation', { name: 'Breadcrumb' });
  await expect(breadcrumb.getByRole('link', { name: 'Races' })).toHaveAttribute('href', '/races');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('the skip link moves keyboard focus to the main landmark', async ({ page }) => {
  await page.goto('/');
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Warlords Hub', exact: true })).toBeVisible();
  const skip = page.getByRole('link', { name: 'Skip to main content' });
  await page.keyboard.press('Tab');
  await expect(skip).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(main).toBeFocused();
});

const newPages = [
  ['/races', 'Races', false],
  ['/production/tasks', 'Tasks', false],
  ['/production/assets', 'Assets', false],
  ['/guide', 'Design guide', false],
  ['/reference/units/URES', 'Moss Sentinel (URES)', false],
  ['/design/vision', 'Vision', false],
  ['/design/decisions', 'Decisions', false],
  ['/design/decisions/patrol-radius', 'Patrol radius settled', false],
  ['/races/rangers/buildings/hall', 'Watch Hall', false],
  ['/races/rangers/tech-tree', 'Rangers tech tree', false],
  ['/races/unknown/hero', 'Race hero'],
  ['/heroes', 'Heroes', false],
  ['/heroes/professions/warrior', 'Profession'],
  ['/heroes/classes/warden', 'Hero class'],
  ['/heroes/abilities/rally', 'Ability'],
  ['/heroes/skills/leadership', 'Skill'],
  ['/heroes/items/compass', 'Item'],
  ['/magic', 'Magic', false],
  ['/magic/air', 'School'],
  ['/magic/air/spells/gust', 'Spell'],
  ['/world/maps/valley', 'Map'],
  ['/world/frontier/maps/valley', 'Map'],
  ['/world/campaign', 'World map', false],
  ['/world/neutral', 'Neutrals', false],
  ['/world/neutral/units/wolf', 'Wolf', false],
  ['/world/neutral/objects/mine', 'Neutral objects'],
  ['/mechanics', 'Mechanics', false],
  ['/mechanics/economy', 'Economy', false],
  ['/mechanics/combat', 'Combat', false],
  ['/mechanics/progression', 'Progression', false],
  ['/balance', 'Balance'],
  ['/attributes', 'Attributes'],
  ['/production/playtests', 'Playtests', false],
  ['/production/playtests/skirmish', 'Playtests', false],
];

test('new pages fit a 360 by 640 viewport', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  for (const [url, title, stub = true] of newPages) {
    await test.step(url, async () => {
      expect((await page.goto(url)).status()).toBe(200);
      const main = page.getByRole('main');
      await expect(main.getByRole('heading', { name: title, level: 1, exact: true })).toBeVisible();
      if (stub) await expect(main.getByRole('region', { name: 'Empty state' })).toBeVisible();
      if (url === '/production/playtests/skirmish') {
        await expect(main.getByRole('region', { name: 'Playtest details' })
          .getByText('Playtest not found in content/playtests/.', { exact: true })).toBeVisible();
      }
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
    });
  }
});

test('an unknown HTML page displays the missing page in the Hub shell', async ({ page }) => {
  expect((await page.goto('/unknown-page')).status()).toBe(404);
  await expect(page.getByRole('heading', { name: 'Page not found' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Warlords Hub', exact: true })).toBeVisible();
});

test('every page route module exports a renderer in the browser', async ({ page }) => {
  expect((await page.goto('/')).status()).toBe(200);
  const missing = await page.evaluate(async () => {
    const { routes } = await import('/routes.js');
    const pages = routes.filter(([, , redirect]) => !redirect);
    const results = await Promise.all(pages.map(async ([id]) => {
      try {
        const module = await import('/pages/' + id + '.js');
        return typeof module.default === 'function' ? null : id;
      } catch {
        return id;
      }
    }));
    return results.filter(Boolean);
  });
  expect(missing).toEqual([]);
});
