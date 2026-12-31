import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { png } from './art-helpers.js';
import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'catalog', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

const launches = async hub => (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8').catch(() => '')).trim().split('\n').filter(Boolean)
  .map(line => JSON.parse(line)).filter(args => args[1] === 'launch').map(args => args[args.indexOf('--prompt') + 1]);
async function finish(hub) {
  const { agents } = JSON.parse(await readFile(join(hub.orca, 'state.json'), 'utf8'));
  await writeFile(join(hub.orca, 'state.json'), JSON.stringify({ agents: agents.map(agent => ({ ...agent, state: 'done' })) }));
}
async function prepare(page, request, unit, unitId, name, keys) {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await request.post('/api/art', { data: { race: 'dwarves', unit, name, unitId, kind: 'building' } });
  return async (...more) => {
    for (const key of more) {
      const answer = await request.post('/api/art/dwarves/' + unit + '/' + key + '/files?name=' + (/^(model|animation)/.test(key) ? 'a.fbx' : 'sheet.png'),
        { headers: { 'Content-Type': 'application/octet-stream' }, data: png() });
      expect(answer.ok(), key).toBe(true);
    }
  };
}
const levelOne = ['views/body', 'concept/stage-1', 'concept/stage-2', 'views/stage-1', 'views/stage-2',
  'model/body', 'model/light', 'model/stage-1', 'model/stage-2', 'animation/construction'];

test('a building with a finished level 1 goes on with the others, together or alone (T372)', async ({ page, request, hub }) => {
  test.setTimeout(90_000);
  const initial = (await launches(hub)).length;
  const add = await prepare(page, request, 'eyrie', 'bae0', 'Eyrie', []);
  await add('concept/option-a', 'concept/option-b', 'concept/option-c', 'concept/character');
  await request.post('/api/art/dwarves/eyrie/concept/character/approve', { data: { version: 'v001' } });
  await add(...levelOne);
  await request.post('/api/art/dwarves/eyrie/model/assembled/files?name=in-game.png', { headers: { 'Content-Type': 'application/octet-stream' }, data: png() });
  expect((await page.request.post('/api/flow/dwarves/eyrie/finish', { data: { version: 'v001' } })).ok()).toBe(true);

  await page.goto('/production/flow');
  const card = page.getByRole('region', { name: 'Next step' }).getByRole('article', { name: 'Eyrie' });
  await expect(card).toContainText('Level 2: Make the concept');
  await card.getByRole('link', { name: 'Level 3' }).tap();
  await expect(page).toHaveURL(/\/production\/art\/dwarves\/eyrie\?level=3$/);
  const tabs = page.getByRole('navigation', { name: 'Level', exact: true });
  const flow = page.getByRole('region', { name: 'Flow', exact: true });
  await expect(tabs.getByRole('button', { name: 'Level 3' })).toHaveAttribute('aria-current', 'true');
  await expect(flow).toContainText('Level 2 needs its approved concept first.');
  await expect(flow.getByRole('button', { name: 'Make the concept' })).toHaveCount(0);

  await tabs.getByRole('button', { name: 'Level 2' }).tap();
  await expect(page).toHaveURL(/\?level=2$/);
  await expect(tabs.getByRole('button', { name: 'Level 2' })).toBeFocused();
  await expect(flow.getByLabel('Levels in this run')).toHaveValue('3');
  await flow.getByRole('button', { name: 'Make the concept' }).tap();
  await expect.poll(async () => (await launches(hub)).length).toBe(initial + 1);
  expect((await launches(hub))[initial]).toMatch(/^Eyrie \(dwarves\), levels 2 and 3: make the concept/);

  await add('concept/level-2', 'concept/level-3');
  await finish(hub);
  await expect(flow.getByRole('article', { name: 'Level 3' })).toBeVisible({ timeout: 25_000 });
  await flow.getByLabel('Levels in this run').selectOption({ label: 'Only level 2' });
  await expect(flow.getByRole('article', { name: 'Level 3' })).toHaveCount(0);
  await flow.getByRole('button', { name: 'Approve and make the four sides' }).tap();
  await expect.poll(async () => (await launches(hub)).length).toBe(initial + 2);
  const { slots } = await (await request.get('/api/art/dwarves/eyrie')).json();
  expect([slots['concept/level-2'].approved, slots['concept/level-3'].approved]).toEqual(['v001', null]);
});

test('each level shows only its own art, and the rest of the page follows it (T372)', async ({ page, request }) => {
  const add = await prepare(page, request, 'citadel', 'bkd0', 'Citadel', []);
  await add('concept/character', 'views/body', 'concept/level-2', 'views/level-2', 'model/level-2-light');
  await page.goto('/production/art/dwarves/citadel');
  await page.getByRole('button', { name: 'Open all' }).tap();
  await expect(page.getByRole('article', { name: 'views/body' })).toBeVisible();
  await expect(page.getByRole('article', { name: /level-2/ })).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'Art steps' })).toBeVisible();

  await page.getByRole('navigation', { name: 'Level', exact: true }).getByRole('button', { name: 'Level 2' }).tap();
  for (const name of ['concept/level-2', 'views/level-2', 'model/level-2-light']) await expect(page.getByRole('article', { name })).toBeVisible();
  await expect(page.getByRole('article', { name: 'views/body' })).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'Art steps' })).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Full building · Level 2' })).toBeVisible();
  await page.getByRole('region', { name: 'Views', exact: true }).getByText('Add a slot').first().tap();
  const form = page.getByRole('form', { name: 'Add a views slot' });
  await form.getByLabel('Slot name').fill('roof');
  await form.getByLabel('File').setInputFiles({ name: 'a.png', mimeType: 'image/png', buffer: png() });
  await form.getByRole('button', { name: 'Upload' }).tap();
  await expect(page.getByRole('article', { name: 'views/level-2-roof' })).toBeVisible();
  await page.reload();
  await expect(page.getByRole('heading', { name: 'Full building · Level 2' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test('a building without levels has no switch, and the Art flow explains the levels (T372)', async ({ page, request }) => {
  await prepare(page, request, 'armory', 'baar', 'Armory', []);
  await page.goto('/production/art/dwarves/armory');
  await expect(page.getByRole('region', { name: 'Flow', exact: true })).toBeVisible();
  await expect(page.getByRole('navigation', { name: 'Level', exact: true })).toHaveCount(0);
  await page.goto('/production/unit-standard');
  const steps = page.getByRole('region', { name: 'Building steps' });
  await expect(steps).toContainText('Upgrade animation');
  await expect(steps).toContainText('A mine stands on the map with its level');
  await expect(steps).not.toContainText('{level}');
});
