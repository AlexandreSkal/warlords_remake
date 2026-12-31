import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
test.describe.configure({ mode: 'serial' });

const add = (request, slot, name = 'sheet.png') => request.post('/api/art/minotaurs/fern/' + slot + '/files?name=' + name,
  { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') });
async function launches(hub) {
  try {
    const log = await readFile(join(hub.orca, 'calls.jsonl'), 'utf8');
    return log.split('\n').filter(Boolean).map(line => JSON.parse(line)).filter(args => args[1] === 'launch');
  } catch (error) {
    if (error.code === 'ENOENT') return [];
    throw error;
  }
}
const launched = (hub, count) => expect.poll(async () => (await launches(hub)).length, { timeout: 15_000 }).toBe(count);
const setAgents = async (hub, state) => {
  const { agents } = JSON.parse(await readFile(join(hub.orca, 'state.json'), 'utf8'));
  await writeFile(join(hub.orca, 'state.json'), JSON.stringify({ agents: agents.map(agent => ({ ...agent, state })) }));
};
async function pair(page, request) {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.getByLabel('Code').fill(code);
  await page.getByRole('button', { name: 'Pair', exact: true }).tap();
}

test('from the phone: pair, start, choose, approve and answer', async ({ page, request, hub }) => {
  test.setTimeout(120_000);
  // Other files on this worker may have launched agents in the same fake Hub.
  const initial = (await launches(hub)).length;
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'fern', name: 'Fern' } });
  await page.goto('/production/flow');
  const card = page.getByRole('article', { name: 'Fern' });
  await expect(card).toContainText('Create three concepts');
  await card.getByRole('link', { name: 'Fern' }).tap();

  const flow = page.getByRole('region', { name: 'Flow' });
  await flow.getByRole('button', { name: 'Create three concepts' }).tap();
  await pair(page, request);
  await expect(flow.getByText('Working on it')).toBeVisible();
  await expect(flow.getByRole('button', { name: 'Create three concepts' })).toHaveCount(0);
  expect(await launches(hub)).toHaveLength(initial + 1);

  // Claude asks something; the owner answers from the Hub.
  await setAgents(hub, 'waiting');
  await expect(flow.getByText('Needs you')).toBeVisible({ timeout: 15_000 });
  await flow.getByText('Read and answer').tap();
  await expect(flow.getByText('All of it')).toBeVisible();
  await flow.getByLabel('Answer Claude').fill('Yes, green cloak');
  await flow.getByRole('button', { name: 'Send' }).tap();
  await expect(page.getByText('Sent to Claude.')).toBeVisible();

  for (const letter of 'abc') await add(request, 'concept/option-' + letter);
  await setAgents(hub, 'done');
  await page.reload();
  await expect(flow.getByRole('article')).toHaveCount(3);
  await flow.getByText('Not good? Three other concepts').tap();
  await flow.getByLabel('What should change?').fill('Too clean');
  await flow.getByRole('button', { name: 'Three other concepts' }).tap();
  await launched(hub, initial + 2);
  expect((await launches(hub)).at(-1).join(' ')).toContain('Too clean');

  await setAgents(hub, 'done');
  await expect(flow.getByRole('button', { name: 'Choose Option B' })).toBeVisible({ timeout: 15_000 });
  await flow.getByRole('button', { name: 'Choose Option B' }).tap();
  await launched(hub, initial + 3);
  await add(request, 'concept/character');
  await setAgents(hub, 'done');
  await flow.getByRole('button', { name: 'Approve and make the views' }).tap({ timeout: 15_000 });
  await launched(hub, initial + 4);
  const art = await (await request.get('/api/art/minotaurs/fern')).json();
  expect(art.slots['concept/option-b'].approved).toBe('v001');
  expect(art.slots['concept/character'].approved).toBe('v001');
});

test('a card sends a request straight to Claude on a paired phone', async ({ page, request, hub }) => {
  await setAgents(hub, 'done');
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await page.request.post('/api/devices/pair', { data: { code } });
  const before = (await launches(hub)).length;
  await page.goto('/production/art/rangers/scout');
  await page.getByRole('button', { name: 'Open all' }).tap();
  const card = page.getByRole('article', { name: 'model/body' });
  await card.getByRole('button', { name: 'Request new version' }).tap();
  await card.getByLabel('What should change?').fill('Fewer triangles');
  await card.getByRole('button', { name: 'Send to Claude' }).tap();
  await launched(hub, before + 1);
  expect((await launches(hub)).at(-1).join(' ')).toContain('new version of `model/body`');
});
