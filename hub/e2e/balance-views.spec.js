import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

test('the damage matrix scrolls inside its own keyboard-accessible region on a phone', async ({ page }) => {
  const units = Array.from({ length: 6 }, (_, index) => ({
    id: String(index), name: 'Long unit name ' + index, race: index === 0 ? 'guard' : 'riders',
    derivedTier: index === 5 ? 2 : 1,
  }));
  await page.route('**/api/balance?view=matrix', route => route.fulfill({
    json: { units, values: units.map(() => units.map(() => 0.8)) },
  }));
  await page.goto('/systems/combat');
  // Mount the component independently until its destination page is in scope.
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Combat', level: 1 })).toBeVisible();
  await main.evaluate(async node => {
    const { damageMatrix } = await import('/components/matrix.js');
    node.append(damageMatrix());
  });
  const section = main.getByRole('region', { name: 'Effective damage matrix' });
  const scroll = section.getByRole('region', { name: 'Matchup table scroll area' });
  await expect(scroll.getByRole('table')).toContainText('0.8');
  expect(await scroll.evaluate(node => node.scrollWidth > node.clientWidth)).toBe(true);
  await scroll.focus();
  await expect(scroll).toBeFocused();
  await section.getByLabel('Race').selectOption('guard');
  await expect(scroll.getByRole('rowheader')).toHaveCount(1);
  await expect(scroll.getByRole('columnheader')).toHaveCount(7);
  await section.getByLabel('Race').selectOption('');
  await section.getByLabel('Tier').selectOption('2');
  await expect(scroll.getByRole('rowheader')).toHaveCount(1);
  await expect(scroll.getByRole('rowheader', { name: 'Long unit name 5' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

const scout = { id: 'scout', name: 'Scout', race: 'rangers', derivedTier: 1 };

for (const view of [
  {
    path: '/races', heading: 'Races', label: 'Cost/power curve',
    module: 'power-curve', component: 'costPowerCurve', query: 'curve',
    result: { points: [{ unit: scout, cost: 5, power: 8, status: 'Dominated' }] },
    text: 'Dominated',
  },
  {
    path: '/races/rangers', heading: 'Rangers', label: 'Counter coverage',
    module: 'counter-coverage', component: 'counterCoverage', query: 'coverage', arg: 'rangers',
    result: { coverage: [{ threat: 'mounted', kind: 'Tag', counter: null, status: 'No counter' }] },
    text: 'No counter',
  },
  {
    path: '/races/rangers/units/scout', heading: 'Scout', label: 'Effective against',
    module: 'counter-coverage', component: 'effectiveAgainst', query: 'unit', arg: scout,
    result: { best: [{ target: { id: 'rider', race: 'riders', name: 'Rider' }, damage: 4 }], worst: [] },
    text: 'Rider', role: 'link',
  },
  {
    path: '/heroes/classes/trail-warden', heading: 'Trail Warden', label: 'Hero vs army',
    module: 'hero-vs-army', component: 'heroVsArmy', query: 'hero', arg: 'trail-warden',
    result: { band: { min: 0.4, max: 0.6 }, series: [{ name: 'Ranger Champion', rows: [
      { level: 1, xp: 0, tier: 1, power: 70, army: 30, share: 0.7, status: 'Outside band' },
    ] }] },
    text: 'Outside band',
  },
]) {
  test(view.label + ' displays its results at phone width', async ({ page }) => {
    await page.route(url => url.pathname === '/api/balance' && url.searchParams.get('view') === view.query,
      route => route.fulfill({ json: view.result }));
    await page.goto(view.path);
    const main = page.getByRole('main');
    await expect(main.getByRole('heading', { name: view.heading, level: 1 })).toBeVisible();
    await main.evaluate(async (node, { module, component, arg }) => {
      const exports = await import('/components/' + module + '.js');
      node.append(exports[component](arg));
    }, view);
    const section = main.getByRole('region', { name: view.label }).last();
    await expect(section.getByRole(view.role ?? 'cell', { name: view.text, exact: true })).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
  });
}

test('the balance API uses design content served by the Hub', async ({ request }) => {
  const response = await request.get('/api/balance?view=matrix');
  expect(response.ok()).toBe(true);
  const { units, values } = await response.json();
  const index = units.findIndex(unit => unit.id === 'scout' && unit.race === 'rangers');
  expect(index).toBeGreaterThanOrEqual(0);
  expect(values[index][index]).toBeNull();
});
