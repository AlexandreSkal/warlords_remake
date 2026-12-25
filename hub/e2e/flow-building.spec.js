import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'catalog', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

// The runs open now end. The tests here share one Hub, which takes three at a time.
async function finish(hub) {
  const { agents } = JSON.parse(await readFile(join(hub.orca, 'state.json'), 'utf8'));
  await writeFile(join(hub.orca, 'state.json'), JSON.stringify({ agents: agents.map(agent => ({ ...agent, state: 'done' })) }));
}

test('from the page of a building to its approved concept, on the phone (T229)', async ({ page, request, hub }) => {
  test.setTimeout(120_000);
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  const launches = async () => (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8')).trim().split('\n').map(line => JSON.parse(line)).filter(args => args[1] === 'launch');
  const add = slot => request.post('/api/art/minotaurs/eyrie/' + slot + '/files?name=sheet.png',
    { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') });

  await page.goto('/races/minotaurs/buildings/bae0');
  await page.getByRole('region', { name: 'Art pipeline' }).getByRole('button', { name: 'Create three concepts' }).tap();
  await expect(page).toHaveURL(/\/production\/art\/minotaurs\/eyrie$/);
  const flow = page.getByRole('region', { name: 'Flow' });
  await expect(flow.getByText('Working on it')).toBeVisible();
  const art = async () => (await request.get('/api/art/minotaurs/eyrie')).json();
  expect(await art()).toMatchObject({ name: 'Eyrie', kind: 'building', unitId: 'bae0' });
  expect((await launches()).at(-1).join(' ')).toContain('(a building)');

  for (const letter of 'abc') await add('concept/option-' + letter);
  await finish(hub);
  await flow.getByRole('button', { name: 'Choose Option A' }).tap({ timeout: 25_000 });
  await expect.poll(async () => (await launches()).length, { timeout: 15_000 }).toBe(2);
  await add('concept/character');
  await finish(hub);
  await flow.getByRole('button', { name: 'Approve and make the sides and stages' }).tap({ timeout: 25_000 });
  await expect.poll(async () => (await launches()).length, { timeout: 15_000 }).toBe(3);
  expect((await art()).slots['concept/character'].approved).toBe('v001');

  await page.goto('/races/minotaurs/buildings/bae0');
  await expect(page.getByRole('link', { name: 'Open the art pipeline' })).toHaveAttribute('href', '/production/art/minotaurs/eyrie');
});

test('the last stage puts a building in Unreal and ends when the owner approves it there (T371)', async ({ page, request, hub }) => {
  test.setTimeout(120_000);
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'forge', name: 'Forge', kind: 'building' } });
  const add = (slot, name = 'sheet.png') => request.post('/api/art/minotaurs/forge/' + slot + '/files?name=' + name,
    { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') });
  const approve = slot => request.post('/api/art/minotaurs/forge/' + slot + '/approve', { data: { version: 'v001' } });
  for (const slot of ['concept/option-a', 'concept/character']) { await add(slot); await approve(slot); }
  for (const slot of ['views/body', 'concept/stage-1', 'concept/stage-2', 'views/stage-1', 'views/stage-2', 'model/body', 'model/light', 'model/stage-1', 'model/stage-2']) {
    await add(slot);
    await approve(slot);
  }
  await add('animation/construction');
  await finish(hub);
  await page.goto('/production/art/minotaurs/forge');
  const flow = page.getByRole('region', { name: 'Flow' });
  const full = page.getByRole('region', { name: 'Full unit' });
  await expect(full).toContainText('6 of 8 art steps');
  await flow.getByRole('button', { name: 'Approve and add it to Unreal' }).tap();
  await expect(flow.getByText('Working on it')).toBeVisible({ timeout: 25_000 });
  await add('model/assembled', 'in-game.png');
  await finish(hub);
  await flow.getByRole('button', { name: 'Approve it in the game' }).tap({ timeout: 25_000 });
  await expect(full).toContainText('8 of 8 art steps');
  await expect(flow).toContainText('Finished: it is in the Unreal game');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.goto('/production/flow');
  await expect(page.getByRole('region', { name: 'Finished' }).getByRole('article', { name: 'Forge' })).toBeVisible();
});

test('the new art form makes a building', async ({ page, request }) => {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New art' });
  await form.getByLabel('Race').fill('minotaurs');
  await form.getByLabel('Type').selectOption({ label: 'Building' });
  await form.getByLabel('Id', { exact: true }).fill('arena');
  await form.getByLabel('Name').fill('Arena');
  await form.getByRole('button', { name: 'Create' }).tap();
  await expect(page).toHaveURL(/\/production\/art\/minotaurs\/arena$/);
  await expect(page.getByRole('region', { name: 'Flow' }).getByRole('button', { name: 'Create three concepts' })).toBeVisible();
  expect((await (await request.get('/api/art/minotaurs/arena')).json()).kind).toBe('building');
});

test('a mine is in Common and starts from its page (T231)', async ({ page, request }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  await page.goto('/races/common/buildings');
  const mines = page.locator('section', { has: page.getByRole('heading', { name: 'Mines', exact: true }) });
  await expect(mines.getByText('Level 3')).toBeVisible();
  await expect(mines).toContainText('Gives gold.');
  await expect(mines).not.toContainText('Cost unavailable');
  await mines.getByRole('link', { name: 'Gold Mine' }).tap();
  await page.getByRole('button', { name: 'Create three concepts' }).tap();
  await expect(page).toHaveURL(/\/production\/art\/common\/gold-mine$/);
  expect(await (await request.get('/api/art/common/gold-mine')).json()).toMatchObject({ kind: 'building', unitId: 'brg0' });
});

test('the quest buildings are in Common too (T234)', async ({ page }) => {
  await page.goto('/races/common/buildings');
  const quests = page.locator('section', { has: page.getByRole('heading', { name: 'Quest buildings', exact: true }) });
  await expect(quests).toContainText('Heroes receive quests here.');
  await expect(quests).not.toContainText('Trains');
  await expect(quests.getByRole('link', { name: 'Pyramid', exact: true })).toBeVisible(); // T253
  await quests.getByRole('link', { name: 'Shrine' }).tap();
  await expect(page.getByRole('button', { name: 'Create three concepts' })).toBeVisible();
});

test('guardians and what magic summons are in Common, the spider eggs with the Dark Elves (T237, T238, T240)', async ({ page, request, hub }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  for (const [race, title, name, note, unit, unitId] of [
    ['common', 'Guardians', 'Clay Guardian', 'Summoned by magic', 'clay-guardian', 'bwgc'],
    ['common', 'Summoned buildings', 'Wall of Ice', 'Summoned by Ice magic', 'wall-of-ice', 'bwic'],
    ['common', 'Summoned buildings', 'Black Portal', 'Summoned by Necromancy magic', 'black-portal', 'bmbp'],
    ['dark-elves', 'Eggs', 'Spider Eggs', 'Laid by the Queen Spider', 'spider-eggs', 'bmeg']]) {
    await page.goto('/races/' + race + '/buildings');
    const section = page.locator('section', { has: page.getByRole('heading', { name: title, exact: true }) });
    await expect(section).toContainText(note);
    await expect(section).not.toContainText(/Trains|Cost unavailable/);
    await section.getByRole('link', { name }).tap();
    await finish(hub);
    await page.getByRole('button', { name: 'Create three concepts' }).tap();
    await expect(page).toHaveURL(new RegExp('/production/art/' + race + '/' + unit + '$'));
    expect(await (await request.get('/api/art/' + race + '/' + unit)).json()).toMatchObject({ name, kind: 'building', unitId });
  }
});

test('an open page shows versions that came without a run it saw (T234)', async ({ page, request }) => {
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'henge', name: 'Henge', kind: 'building' } });
  await page.goto('/production/art/minotaurs/henge');
  const flow = page.getByRole('region', { name: 'Flow' });
  await expect(flow.getByRole('button', { name: 'Create three concepts' })).toBeVisible();
  for (const letter of 'abc') await request.post('/api/art/minotaurs/henge/concept/option-' + letter + '/files?name=sheet.png',
    { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') });
  await expect(flow.getByRole('button', { name: 'Choose Option C' })).toBeVisible({ timeout: 25_000 }); // the page asks every ten seconds
});

test('a building that grows shows every level, on its card, in the Flow and in its art (T243)', async ({ page, request }) => {
  const pictures = place => place.getByRole('img', { name: /^Ziggurat · Level \d$/ });
  const sources = [0, 1, 2].map(level => new RegExp('/icons/buildings/BKH' + level + '\\.png$'));
  const expectAll = async place => {
    await expect(pictures(place)).toHaveCount(3);
    for (const [index, source] of sources.entries()) await expect(pictures(place).nth(index)).toHaveAttribute('src', source);
  };
  await page.goto('/races/minotaurs/buildings');
  const card = page.getByRole('article').filter({ has: page.getByRole('heading', { name: 'Ziggurat', exact: true }) });
  await expectAll(card);
  await expect(card.getByRole('link', { name: 'WBC2 reference →' }).nth(2)).toHaveAttribute('href', '/reference/buildings/BKH2');

  await page.goto('/production/flow');
  const start = page.getByRole('region', { name: 'Start a unit or building' });
  await start.getByLabel('Race').selectOption({ label: 'Minotaurs' });
  await start.getByLabel('Type').selectOption({ label: 'Buildings' });
  await start.getByLabel('Name').selectOption({ label: 'Ziggurat' });
  await expectAll(start);

  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'ziggurat', name: 'Ziggurat', unitId: 'bkh0', kind: 'building' } });
  await request.post('/api/art/minotaurs/ziggurat/concept/character/files?name=sheet.png',
    { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') });
  await page.goto('/production/art/minotaurs/ziggurat');
  const full = page.getByRole('region', { name: /^Full/ });
  await expectAll(full);
  await full.getByRole('button', { name: 'Compare with WBC2' }).tap();
  const dialog = page.getByRole('dialog', { name: 'Compare concept/character' });
  await dialog.getByLabel('Left').selectOption({ label: 'WBC2 original · Level 3' });
  await expect(dialog.getByRole('img', { name: 'Left WBC2 Level 3' })).toHaveAttribute('src', sources[2]);
});
