import { expect, test } from './hub-fixture.js';
import { openSections } from './art-helpers.js';

const page = '/production/art/rangers/moss-sentinel';

test('the owner makes the voice of a unit, hears it beside the original and approves it once', async ({ page: tab, request }) => {
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await tab.goto(page);
  await tab.request.post('/api/devices/pair', { data: { code } });
  const flow = tab.getByRole('region', { name: 'Flow' });
  await expect(flow.getByRole('listitem').filter({ hasText: 'Voice' })).toHaveClass(/flow-todo/);
  await flow.getByRole('button', { name: 'Make the voice' }).click();
  await expect(flow.getByRole('button', { name: 'Listen to the voice' })).toBeVisible();
  await expect(flow.getByRole('button', { name: 'Make the voice' })).toHaveCount(0);
  await flow.getByRole('button', { name: 'Listen to the voice' }).click();

  const card = tab.getByRole('region', { name: 'Voice' }).getByRole('article', { name: 'voice/lines' });
  await expect(card.locator('.art-voice-line h4')).toHaveText(['Select 1', 'Order 1']);
  await expect(card.getByLabel('Select 1, Warlords')).toHaveAttribute('src', /voice\/lines\/v001\/select-1\.wav$/);
  await expect(card.getByLabel('Select 1, WBC2 original')).toHaveAttribute('src', /select-1-original\.wav$/);
  await expect(card.getByRole('button', { name: 'Play all' })).toBeVisible();

  // What the original says, by mouse, by keyboard and by touch (T286).
  const says = card.getByRole('button', { name: 'What Select 1 says' });
  const text = card.getByRole('tooltip', { includeHidden: true });
  await expect(text).toHaveCount(1); // the other line is not written down
  await expect(text).toHaveText('Yes, commander?');
  await expect(text).toBeHidden();
  await says.hover();
  await expect(text).toBeVisible();
  await tab.mouse.move(0, 0);
  await expect(text).toBeHidden();
  await says.focus();
  await expect(text).toBeVisible();
  await tab.keyboard.press('Escape');
  await expect(text).toBeHidden();
  await says.click();
  await tab.mouse.move(0, 0);
  await expect(text).toBeVisible();
  await card.getByRole('button', { name: 'Approve v001' }).click();
  await expect(flow.getByRole('listitem').filter({ hasText: 'Voice' })).toHaveClass(/flow-done/);
});

test('a unit without WBC2 lines has no voice step', async ({ page: tab }) => {
  await tab.goto('/production/art/rangers/scout');
  await openSections(tab);
  await expect(tab.getByRole('region', { name: 'Flow' }).getByText('Voice')).toHaveCount(0);
});

test('the Flow page makes a voice without opening the unit', async ({ page: tab, request }) => {
  await request.delete('/api/art/rangers/moss-sentinel/voice/lines');
  await tab.goto('/production/flow');
  const card = tab.getByRole('article', { name: 'Moss Sentinel' });
  await card.getByRole('button', { name: 'Make the voice' }).click();
  await tab.waitForTimeout(200);
  if (await tab.getByLabel('Code').isVisible()) {
    const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
    await tab.getByLabel('Code').fill(code);
    await tab.getByRole('button', { name: 'Pair', exact: true }).click();
  }
  await expect(card.getByRole('link', { name: 'Listen to the voice' })).toBeVisible();
});
