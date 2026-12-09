import { expect, test } from './hub-fixture.js';

test('the search index links fixture records to their canonical pages', async ({ request }) => {
  const response = await request.get('/api/search-index');
  expect(response.status()).toBe(200);
  const entries = await response.json();
  expect(entries).toEqual(expect.arrayContaining([
    { type: 'Units', title: 'Sentinel', url: '/races/rangers/units/sentinel' },
    { type: 'Reference', title: 'Moss Sentinel', url: '/reference/units/URES' },
    { type: 'Guide', title: 'Combat positioning', url: '/guide/combat-positioning' },
    { type: 'Tasks', title: 'T101 · Define patrol routes', url: '/production/tasks/T101' },
  ]));
});
