import { mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { expect, test } from './hub-fixture.js';

const sides = (index, worth) => [1, 2].map(side => ({ side, stock: [100, 100, 100, 100], earned: [index * 10, 0, 0, 0], wasted: [0, 0, 0, 0], limit: 1000,
  army: index, armyLimit: 40, soldiers: index * side, idle: 0, builders: 2, buildings: 4, citadel: 1, mines: 3, worth: worth * side, lost: index, killed: index }));
const side = (number, computer) => ({ side: number, race: 'dwarves', computer, orders: 3, commands: { train: 2 }, buildings: {},
  units: { 'dwarf-runner': { made: 6, lost: 2, killed: 3, dealt: 120, taken: 80 } } });
const match = (id, extra) => ({ format: 'warlords-match', version: 1, id, state: 'won', kind: 'computer', started: '2026-12-24T18:30:00.000Z', map: 'L_Match', seed: 7,
  seconds: 600, winner: 2, build: 'abc1234', batch: 'night', dropped: 0, sides: [side(1, true), side(2, true)],
  samples: Array.from({ length: 41 }, (_, index) => ({ t: index * 15, frame: 10, worst: 20, sides: sides(index, index * 50) })),
  events: [{ t: 30, side: 1, kind: 'built', text: 'armory, level 1', at: [1, 2] }], problems: [], ...extra });
const byHand = '20261224-190000-9';

test.beforeAll(async ({ hub }) => {
  const folder = join(hub.media, 'matches');
  await mkdir(folder, { recursive: true });
  const records = [match('20261224-183000-7'), match('20261224-184000-8', { problems: [{ kind: 'stuck', text: 'dwarf-runner does not get on (Move)', side: 1, times: 4, first: 90, last: 200, places: [[3, 4]] }] }),
    match(byHand, { kind: 'player', batch: '', winner: 1, sides: [side(1, false), side(2, true)], events: [{ t: 61, side: 1, kind: 'mark', text: byHand + '-1.png', at: [3, 4] }] })];
  for (const record of records) await writeFile(join(folder, record.id + '.json'), JSON.stringify(record));
  await writeFile(join(folder, byHand + '-1.png'), Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64'));
});

test('the list sums up a batch and leads to a match', async ({ page }) => {
  await page.goto('/production/matches');
  const batch = page.getByRole('article', { name: 'Batch night' });
  await expect(batch).toContainText('2 matches, 2 with a winner: side 2 won 2');
  await expect(batch).toContainText('In 1 of 2 matches, as: dwarf-runner does not get on');
  await expect(page.getByRole('table', { name: 'Matches' }).locator('tbody tr')).toHaveCount(3);
  await page.getByRole('link', { name: 'Big battles' }).click();
  await expect(page.getByText('No match of this kind yet.')).toBeVisible();
  await expect(batch).toHaveCount(0);
  await page.getByRole('link', { name: 'Played by hand' }).click();
  await expect(page.getByRole('table', { name: 'Matches' }).locator('tbody tr')).toHaveCount(1);
  await expect(batch).toHaveCount(0);
  await page.getByRole('table', { name: 'Matches' }).getByRole('link').click();
  await expect(page).toHaveURL(new RegExp(byHand + '$'));
});

test('a match shows its findings, the marked picture, charts and numbers', async ({ page }) => {
  await page.goto('/production/matches/' + byHand);
  await expect(page.getByText('Side 1 (player) won')).toBeVisible();
  const found = page.getByRole('region', { name: 'What was found' });
  await expect(found).toContainText('Marked by the player.');
  await expect.poll(() => found.getByRole('img').evaluate(image => image.naturalWidth)).toBe(1);
  const chart = page.getByRole('figure').filter({ hasText: 'Soldiers' });
  await expect(chart).toContainText('10:00');
  await expect(chart).toContainText('80 Side 2');
  await chart.getByRole('img').focus();
  await page.keyboard.press('ArrowLeft');
  await expect(chart).toContainText('78 Side 2');
  await page.getByText('The numbers').click();
  await expect(page.getByRole('table', { name: 'Numbers over time' }).locator('tbody tr')).toHaveCount(41);
  await expect(page.getByRole('table', { name: 'Units of side 1' })).toContainText('dwarf runner');
});

test('a match that is not there says so', async ({ page, request }) => {
  await page.goto('/production/matches/none');
  await expect(page.getByText('Match not found')).toBeVisible();
  expect((await request.get('/match-pictures/none.png')).status()).toBe(404);
});

test.describe('on a phone', () => {
  test.use({ viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true });
  for (const path of ['', '/' + byHand]) {
    test('nothing goes sideways at matches' + path, async ({ page }) => {
      await page.goto('/production/matches' + path);
      await expect(page.getByRole('table').first()).toBeVisible();
      expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);
    });
  }
});
