import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'catalog', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

const dot = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64');

test('the upgrades of a building are drawn from its flow and seen together (T553)', async ({ page, request, hub }) => {
  test.setTimeout(90_000);
  const row = (race, code, name, number, drawing, building) => ({ race, code, name, building, number, drawing, icon: 'icons/upgrades/' + race + '/' + code + '.png' });
  const rows = [row('orcs', 'PHAG', 'Haggle', null, 'PHAG', 'BPOO'), row('minotaurs', 'PMO0', 'Morale (I)', 1, 'PMO0', 'BPFR'), row('minotaurs', 'PMO1', 'Morale (II)', 2, 'PMO0', 'BPFR')];
  const reference = join(hub.content, '../catalog');
  await writeFile(join(reference, 'upgrades.json'), JSON.stringify(rows));
  for (const { icon } of rows) { await mkdir(dirname(join(reference, icon)), { recursive: true }); await writeFile(join(reference, icon), dot); }
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'feast-hall', name: 'Feast Hall', kind: 'building', unitId: 'bpfr' } });
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  const launches = async () => (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8').catch(() => '')).split('\n').filter(Boolean).map(line => JSON.parse(line)).filter(args => args[1] === 'launch').map(args => args.join(' '));

  await page.goto('/production/art/minotaurs/feast-hall');
  const flow = page.getByRole('region', { name: 'Flow' });
  const part = flow.getByRole('group', { name: 'Upgrades' });
  await expect(part).toContainText('0 of 2 have a picture');
  await expect(part.getByRole('img', { name: 'Morale (II), WBC2 original' })).toBeVisible();
  await expect.poll(() => part.getByRole('img', { name: 'Morale (II), WBC2 original' }).evaluate(image => image.naturalWidth)).toBeGreaterThan(0);
  await page.goto('/production/upgrades');
  await expect(page.getByLabel('Civilization')).toHaveValue('minotaurs');
  await page.goBack();
  await part.getByRole('button', { name: 'Draw the missing pictures' }).tap();
  await expect.poll(async () => (await launches()).at(-1) ?? '').toContain('upgrade/morale-2');
  // The stages do not wait for it.
  await expect(flow.getByRole('button', { name: 'Create three concepts' })).toBeVisible();
  await expect(part.getByRole('button', { name: 'Draw the missing pictures' })).toHaveCount(0);

  for (const slot of ['morale-1', 'morale-2']) {
    expect((await request.post('/api/art/minotaurs/feast-hall/upgrade/' + slot + '/files?name=card.png', { headers: { 'Content-Type': 'application/octet-stream' }, data: dot })).ok()).toBe(true);
  }
  const { agents } = JSON.parse(await readFile(join(hub.orca, 'state.json'), 'utf8'));
  await writeFile(join(hub.orca, 'state.json'), JSON.stringify({ agents: agents.map(agent => ({ ...agent, state: 'done' })) }));

  await page.goto('/production/upgrades');
  await expect(page.getByLabel('Civilization')).toHaveValue('minotaurs');
  const hall = page.getByRole('region', { name: 'Feast Hall' });
  await expect(hall.getByRole('img', { name: 'Morale (I)', exact: true })).toHaveAttribute('src', /upgrade\/morale-1\/v001\/card\.png$/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await hall.getByText('Not good? Ask for another one').tap();
  await expect(hall.getByLabel('Which one?').getByRole('option')).toHaveText(['Morale (I), Morale (II)']);
  await hall.getByLabel('What should change?').fill('A warmer light');
  await hall.getByRole('button', { name: 'Draw it again' }).tap();
  await expect.poll(async () => (await launches()).at(-1)).toContain('A warmer light');

  await page.getByLabel('Civilization').selectOption('orcs');
  await expect(page.getByRole('region', { name: 'BPOO' })).toContainText('They come when you start this building');
  await expect(page.getByRole('button', { name: 'Draw the missing pictures' })).toHaveCount(0);
});
