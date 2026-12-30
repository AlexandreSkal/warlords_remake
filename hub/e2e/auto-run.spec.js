import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ referenceFixture: 'catalog', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
test.describe.configure({ mode: 'serial' });

const launches = async hub => (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8').catch(() => '')).split('\n').filter(Boolean).map(line => JSON.parse(line)).filter(args => args[1] === 'launch');
test.beforeEach(async ({ page, request }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
});

test('one press does everything of a unit, and the owner sees what the reviewer approved (T650)', async ({ page, request, hub }) => {
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'fern', name: 'Fern' } });
  await page.goto('/production/art/minotaurs/fern');
  const flow = page.getByRole('region', { name: 'Flow' });
  await flow.getByText('Do everything, up to Unreal').tap();
  await expect(flow.getByText(/Options, Concept, Views, 3D, Rig, Animation, Unreal/)).toBeVisible();
  await flow.getByLabel('What should Claude know?').fill('Green cloak');
  await flow.getByRole('button', { name: 'Do everything' }).tap();
  await expect(flow.getByText(/a reviewer approves each result/)).toBeVisible();
  await expect(flow.getByRole('button', { name: 'Create three concepts' })).toHaveCount(0);
  await expect(flow.getByRole('group', { name: 'VFX' })).toHaveCount(0);
  const [args] = await launches(hub);
  expect(args.join(' ')).toContain('do everything, up to the Unreal game');
  expect(args.join(' ')).toContain('Green cloak');

  // The run ended after the reviewer approved one thing.
  await request.post('/api/art/minotaurs/fern/concept/option-a/files?name=sheet.png', { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') });
  const file = join(hub.content, 'art/minotaurs/fern/art.json');
  const art = JSON.parse(await readFile(file, 'utf8'));
  const slot = art.slots['concept/option-a'];
  Object.assign(slot, { approved: 'v001', status: 'approved' });
  slot.versions[0].approval = { by: 'reviewer', reason: 'Every part of the original is there', date: '2026-12-29T12:00:00.000Z' };
  await writeFile(file, JSON.stringify(art));
  const { agents } = JSON.parse(await readFile(join(hub.orca, 'state.json'), 'utf8'));
  await writeFile(join(hub.orca, 'state.json'), JSON.stringify({ agents: agents.map(agent => ({ ...agent, state: 'done' })) }));
  await page.reload();
  // The Hub asks Orca again after some seconds.
  await expect(flow.getByText('Do everything, up to Unreal')).toBeVisible({ timeout: 15_000 });
  await flow.getByText('Approved by the reviewer, not by you (1)').tap();
  await expect(flow.getByRole('list', { name: 'Approved by the reviewer' })).toContainText('Every part of the original is there');
  await page.screenshot({ path: process.env.SHOT ?? test.info().outputPath('flow.png') });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

test('a unit without art starts with everything from the Flow page (T650)', async ({ page, hub }) => {
  const before = (await launches(hub)).length;
  await page.goto('/production/flow');
  const start = page.getByRole('region', { name: 'Start a unit or building' });
  await start.getByLabel('Race').selectOption({ label: 'Minotaurs' });
  await start.getByLabel('Type').selectOption({ label: 'Buildings' });
  await start.getByRole('button', { name: 'Do everything, up to Unreal' }).tap();
  await expect.poll(async () => (await launches(hub)).length).toBe(before + 1);
  expect((await launches(hub)).at(-1).join(' ')).toContain('do everything, up to the Unreal game');
});
