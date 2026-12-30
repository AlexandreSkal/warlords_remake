import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

test('the owner makes the picture of the cards, turns it and sends it to the game (T534)', async ({ page: tab, request, hub }) => {
  await mkdir(join(hub.content, 'balance/units'), { recursive: true });
  await writeFile(join(hub.content, 'balance/units/pebble.json'), JSON.stringify({ id: 'pebble', name: 'Pebble', race: 'minotaurs' }));
  await request.post('/api/art', { data: { race: 'minotaurs', unit: 'pebble', name: 'Pebble' } });
  const { code } = await (await request.post('/api/devices/code', { data: {} })).json();
  await tab.goto('/production/art/minotaurs/pebble');
  await tab.request.post('/api/devices/pair', { data: { code } });
  await tab.reload();
  const flow = tab.getByRole('region', { name: 'Flow' });
  const step = flow.getByRole('list', { name: 'At any time' }).getByRole('listitem').filter({ hasText: 'Picture' });
  const part = flow.getByRole('group', { name: 'Picture' });
  await expect(step).toHaveClass(/flow-todo/);
  await expect(part).toContainText('It needs an animation first');
  await expect(part.getByRole('button')).toHaveCount(0);

  for (const clip of ['idle', 'walk']) {
    expect((await request.post('/api/art/minotaurs/pebble/animation/' + clip + '/files?name=' + clip + '.glb',
      { headers: { 'Content-Type': 'application/octet-stream' }, data: Buffer.from('x') })).ok()).toBe(true);
  }
  await tab.goto('/production/flow');
  const card = tab.getByRole('article', { name: 'Pebble' });
  await card.getByRole('button', { name: 'Make the picture' }).tap();
  await card.getByRole('link', { name: 'Approve the picture' }).tap();
  await expect(part).toBeInViewport();
  await expect(step).toHaveClass(/flow-now/);
  await expect(part.getByRole('img', { name: 'New picture' })).toHaveAttribute('src', /picture\/card\/v001\/card\.png$/);

  await part.getByText('Not good? Turn it').tap();
  await part.getByLabel('Turn', { exact: false }).first().fill('210');
  await part.getByLabel('Pose').selectOption('walk');
  await part.getByRole('button', { name: 'Make it like this' }).tap();
  await expect(part.getByRole('img', { name: 'New picture' })).toHaveAttribute('src', /v002/);
  expect(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await part.getByRole('button', { name: 'Approve the picture' }).tap();
  await expect(step).toHaveClass(/flow-done/);
  await expect(part.getByRole('img', { name: 'Picture on the cards' })).toHaveAttribute('src', '/ui-pictures/pebble.png');
  expect((await request.get('/ui-pictures/pebble.png')).headers()['content-type']).toBe('image/png');
  const { pictures } = JSON.parse(await readFile(join(hub.content, 'ui/pictures/pictures.json'), 'utf8'));
  expect(pictures.pebble).toEqual({ art: 'minotaurs/pebble', clip: 'walk', at: 0, turn: 210, up: 10 });
});
