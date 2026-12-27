import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
test.describe.configure({ mode: 'serial' });

const page = '/production/art/minotaurs/ember';
const add = async (request, key, name) => expect((await request.post('/api/art/minotaurs/ember/' + key + '/files?name=' + name,
  { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') })).ok()).toBe(true);
const prompts = async hub => (await readFile(join(hub.orca, 'calls.jsonl'), 'utf8')).trim().split('\n').map(line => JSON.parse(line)).filter(args => args[1] === 'launch').map(args => args.join(" "));
const finish = async hub => {
  const file = join(hub.orca, 'state.json');
  const { agents } = JSON.parse(await readFile(file, 'utf8'));
  await writeFile(file, JSON.stringify({ agents: agents.map(agent => ({ ...agent, state: 'done' })) }));
};
const step = (scope, name) => scope.getByRole('list', { name: 'At any time' }).getByRole('listitem').filter({ hasText: name });

test('the owner has an effect made, sees it in the game and approves it (T531)', async ({ page: tab, request, hub }) => {
  test.setTimeout(120_000);
  // A unit of its own: the tests of a worker share one Hub.
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'ember', name: 'Ember' } });
  await add(request, 'model/assembled', 'assembled.png');
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await tab.goto(page);
  await tab.request.post('/api/devices/pair', { data: { code } });
  await tab.reload();
  const flow = tab.getByRole('region', { name: 'Flow' });
  const vfx = flow.getByRole('group', { name: 'VFX' });
  await expect(step(flow, 'VFX Concept')).toHaveClass(/flow-todo/);
  await expect(flow.getByRole('list', { name: 'Stages' })).not.toContainText('Voice');
  await expect(vfx).toContainText('It can be linked once Ember is in Unreal.');
  await expect(vfx.getByRole('button', { name: 'Use this effect' })).toHaveCount(0);

  await vfx.getByLabel('What do you want?').fill('Green sparks');
  await vfx.getByRole('button', { name: 'Create a new effect' }).tap();
  await expect(vfx.getByText('Working on it')).toBeVisible();
  expect((await prompts(hub)).at(-1)).toContain('Green sparks');
  // The stages of the unit go on beside it.
  await expect(flow.getByRole('button', { name: 'Create three concepts' })).toBeVisible();

  await add(request, 'vfx/concept', 'sheet.png');
  await add(request, 'model/assembled', 'in-game.png');
  await request.post('/api/art/minotaurs/ember/model/assembled/approve', { data: { version: 'v002' } });
  await finish(hub);
  await expect(vfx.getByText('Is this the effect you want?')).toBeVisible({ timeout: 15_000 });
  await expect(step(flow, 'VFX Concept')).toHaveClass(/flow-now/);
  await vfx.getByRole('button', { name: 'Approve and make it in Unreal' }).tap();
  await expect(flow.getByText('The stages wait while Claude puts the effect in Unreal.')).toBeVisible();
  await expect(flow.getByRole('button', { name: 'Create three concepts' })).toHaveCount(0);

  await add(request, 'vfx/attack', 'effect.mp4');
  await add(request, 'model/assembled', 'in-game.mp4');
  await finish(hub);
  await expect(vfx.getByText('Approving it also approves the new film of the unit.')).toBeVisible({ timeout: 15_000 });
  await tab.goto('/production/flow');
  const card = tab.getByRole('region', { name: /^Needs you/ }).getByRole('article', { name: 'Ember' });
  await card.getByRole('link', { name: 'Approve the effect' }).tap();
  await expect(vfx).toBeInViewport();
  await vfx.getByRole('button', { name: 'Approve the effect' }).tap();
  await expect(step(flow, 'VFX Unreal')).toHaveClass(/flow-done/);
  const { slots } = await (await request.get('/api/art/minotaurs/ember')).json();
  expect([slots['vfx/attack'].approved, slots['model/assembled'].approved]).toEqual(['v001', 'v003']);
});

test('the owner looks at an effect that exists and links it (T531)', async ({ page: tab, request, hub }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await tab.goto(page);
  await tab.request.post('/api/devices/pair', { data: { code } });
  await tab.reload();
  await tab.getByRole('button', { name: 'Open all' }).tap();
  await tab.getByRole('region', { name: 'VFX' }).getByRole('button', { name: 'Create or choose an effect' }).tap();
  const vfx = tab.getByRole('region', { name: 'Flow' }).getByRole('group', { name: 'VFX' });
  await expect(vfx).toBeInViewport();
  await vfx.getByText('Create a new effect or use another').tap();
  // Blood belongs to no unit.
  await expect(vfx.getByLabel('Effect', { exact: true }).getByRole('option')).toHaveText(['Thrown stone', 'Fireball']);
  await vfx.getByLabel('Effect', { exact: true }).selectOption('Fireball');
  await expect(vfx).toContainText('Where it lands.');
  await expect(vfx.getByLabel('A fireball')).toHaveAttribute('src', '/effects-media/blood.mp4');
  expect(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await vfx.getByRole('button', { name: 'Use this effect' }).tap();
  await expect.poll(async () => (await prompts(hub)).at(-1)).toContain('"Fireball" (`fireball`');
  await finish(hub);

  await tab.goto('/game/effects');
  const stone = tab.getByRole('region', { name: 'Thrown stone' });
  await expect(stone.getByRole('link', { name: 'scout' })).toHaveAttribute('href', '/production/art/rangers/scout#vfx');
});
