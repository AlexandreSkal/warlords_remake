import { expect, test } from './hub-fixture.js';

for (const status of [200, 429, 409]) {
  test('task board Update refreshes the header after HTTP ' + status, async ({ page }) => {
    let submitted = false;
    await page.route('**/api/feedback', route => route.fulfill({
      json: submitted ? [{ status: 'pending' }] : [],
    }));
    await page.route('**/api/update/status', route => route.fulfill({
      json: { state: submitted && status === 409 ? 'running' : 'idle' },
    }));
    await page.route('**/api/update', route => {
      expect(route.request().method()).toBe('POST');
      submitted = true;
      return route.fulfill({
        status,
        headers: status === 429 ? { 'Retry-After': '30' } : {},
        json: status === 200 ? { pendingIds: ['fixture'], message: 'Update started.' }
          : { error: status === 409 ? 'An Update is already running.' : 'Update is cooling down.' },
      });
    });
    await page.goto('/production/tasks');
    const panel = page.getByRole('region', { name: 'Update status' });
    const header = page.getByRole('banner');
    await expect(header.locator('#pending')).toHaveText('0 pending');
    await (status === 200 ? header : panel).getByRole('button', { name: 'Update' }).click();
    await expect(page.getByText({
      200: 'Update request saved with 1 pending comment.',
      429: 'Update cooling down. Try again in 30 seconds.',
      409: 'An Update is already running.',
    }[status], { exact: true })).toBeVisible();
    await expect(header.locator('#pending')).toHaveText('1 pending');
    if (status === 409) {
      await expect(panel.getByRole('status')).toHaveText('Update running.');
      await expect(panel.getByRole('button', { name: 'Update' })).toBeDisabled();
    }
  });
}

test('the task board pauses Update polling while hidden and resumes when visible', async ({ page }) => {
  await page.clock.install();
  await page.addInitScript(() => {
    Object.defineProperty(document, 'hidden', { get: () => Boolean(window.fixtureHidden) });
    const fetch = window.fetch;
    window.hiddenStatusRequests = 0;
    window.fetch = (url, ...options) => {
      if (document.hidden && url === '/api/update/status') window.hiddenStatusRequests++;
      return fetch(url, ...options);
    };
  });
  let polls = 0;
  await page.route('**/api/update/status', route => route.fulfill({
    json: { state: ++polls === 1 ? 'idle' : 'running' },
  }));
  await page.goto('/production/tasks');
  const status = page.getByRole('region', { name: 'Update status' }).getByRole('status');
  await expect(status).toHaveText('Update idle.');
  await page.evaluate(() => { window.fixtureHidden = true; });
  await page.clock.fastForward(6000);
  await page.evaluate(() => { window.fixtureHidden = false; });
  await page.clock.fastForward(6000);
  await expect(status).toHaveText('Update running.');
  expect(await page.evaluate(() => window.hiddenStatusRequests)).toBe(0);
});

test('the asset library shows model ownership and metadata at phone width', async ({ page, request }) => {
  const response = await request.get('/api/assets?race=rangers');
  expect(response.status()).toBe(200);
  const { assets, truncated } = await response.json();
  expect(truncated).toBe(false);
  expect(assets).toEqual(expect.arrayContaining([
    expect.objectContaining({
      path: 'races/rangers/units/scout/preview.gltf', type: 'gltf',
      owner: { path: 'races/rangers/units/scout/unit.json', url: '/races/rangers/units/scout' },
      triangles: 2, clips: ['Patrol'], validation: 'valid',
    }),
    expect.objectContaining({ path: 'races/rangers/units/scout/thumbnail.png', type: 'png' }),
  ]));
  expect(assets.some(asset => asset.path.startsWith('neutral/'))).toBe(false);

  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production/assets?race=rangers');
  const library = page.getByRole('region', { name: 'Asset library' });
  const row = library.getByRole('row', { name: /preview\.gltf/ });
  await expect(row.getByRole('link', { name: 'scout' })).toHaveAttribute('href', '/races/rangers/units/scout');
  await expect(row.getByRole('cell', { name: 'Patrol' })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('Production shows empty asset and playtest libraries', async ({ page }) => {
  await page.route('**/api/playtests', route => route.fulfill({ json: [] }));
  await page.goto('/production/playtests');
  await expect(page.getByRole('region', { name: 'Playtest notes' })
    .getByText(/^No playtest notes in content\/playtests\//)).toBeVisible();

  await page.goto('/production/assets?race=unrecorded');
  await expect(page.getByRole('region', { name: 'Asset library' })
    .getByText('No assets found in content/races/unrecorded/.', { exact: true })).toBeVisible();
});

test('playtest notes can be opened and read at phone width', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production/playtests');
  const main = page.getByRole('main');
  await main.getByRole('link', { name: 'Border patrol' }).click();
  await expect(main.getByRole('heading', { level: 1, name: 'Border patrol' })).toBeVisible();
  await expect(main.getByRole('heading', { name: 'Observations' })).toBeVisible();
  await expect(main.getByRole('link', { name: 'scout-patrol' })).toHaveAttribute('href', '/design/decisions/scout-patrol');
  await expect(main.getByText('Scouts held the crossing')).toBeVisible();
  await expect(main.getByText('<img src=x onerror=alert(1)>', { exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});

test('the task board announces a timed-out Update and disables both buttons during cooldown', async ({ page }) => {
  await page.route('**/api/update/status', route => route.fulfill({ json: {
    state: 'idle', retryAfter: new Date(Date.now() + 60000).toISOString(), lastResult: 'timeout',
    deferredCount: 2, logFile: 'update-fixture.log',
  } }));
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/production');
  await expect(page).toHaveURL(/\/production\/tasks$/);
  const status = page.getByRole('region', { name: 'Update status' });
  await expect(status.getByRole('status')).toContainText('Last Update timed out.');
  await expect(status.getByRole('status')).toContainText('Last Update deferred 2 pending comments.');
  await expect(status.getByText('update-fixture.log')).toBeVisible();
  await expect(status.getByRole('button', { name: 'Update' })).toBeDisabled();
  // On a phone this button is under Menu (T175).
  await page.getByRole('button', { name: 'Menu', exact: true }).click();
  await expect(page.getByRole('banner').getByRole('button', { name: 'Update' })).toBeDisabled();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
});
