import { expect, test } from './hub-fixture.js';

const png = color => Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');

// Creates unit art and leaves the page open on it.
async function newArt(page, unit, name) {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New unit art' });
  await form.getByLabel('Race').fill('rangers');
  await form.getByLabel('Unit id').fill(unit);
  await form.getByLabel('Name').fill(name);
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(page).toHaveURL(new RegExp('/production/art/rangers/' + unit + '$'));
}

async function send(page, unit, key, query = {}) {
  await page.evaluate(async ([path, data]) => {
    const bytes = Uint8Array.from(atob(data), char => char.charCodeAt(0));
    const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: bytes });
    if (!response.ok) throw new Error(await response.text());
  }, ['/api/art/rangers/' + unit + '/' + key + '/files?' + new URLSearchParams({ name: 'a.png', ...query }), png().toString('base64')]);
}

test('the overview lists unit art with progress and links to the unit page', async ({ page }) => {
  await page.goto('/production/art');
  await expect(page.getByRole('heading', { level: 1, name: 'Art pipeline' })).toBeVisible();
  await expect(page.getByRole('navigation').getByRole('link', { name: 'Art pipeline' })).toHaveAttribute('aria-current', 'page');
  const row = page.getByRole('row', { name: /Scout/ });
  await expect(row.getByRole('cell', { name: 'concept 1/1' })).toBeVisible();
  await expect(row.getByRole('cell', { name: 'animation 1/1' })).toBeVisible();
  await expect(row.getByRole('img', { name: 'Scout cover' })).toHaveAttribute('src', '/art-media/rangers/scout/concept/body/v001/body.png');
  await row.getByRole('link', { name: 'Scout' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/scout$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Scout · Art' })).toBeVisible();
});

test('a card shows the latest version, says which is approved and keeps the history', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  const slot = page.getByRole('article', { name: 'concept/body' });
  await expect(slot.getByText('Status: review')).toBeVisible();
  await expect(slot.getByRole('img', { name: 'body v002' })).toBeVisible();
  await expect(slot.getByRole('img')).toHaveCount(1);
  await expect(slot.getByText('v002 is waiting for review. Approved: v001.')).toBeVisible();
  await expect(slot.getByRole('button', { name: 'Approve v002' })).toBeVisible();
  await expect(slot.getByRole('form', { name: 'Request a new version of concept/body' })).toBeHidden();
  await expect(slot.getByRole('form', { name: 'Upload a new version of concept/body' })).toBeHidden();
  await slot.getByRole('button', { name: 'Request new version' }).click();
  await expect(slot.getByRole('form', { name: 'Request a new version of concept/body' })).toBeVisible();
  await slot.getByText('Upload a new version').click();
  await expect(slot.getByRole('form', { name: 'Upload a new version of concept/body' })).toBeVisible();
  await slot.getByRole('button', { name: 'History (2)' }).click();
  const history = slot.getByRole('list', { name: 'Versions of concept/body' });
  await expect(history.getByRole('listitem')).toHaveCount(2);
  await expect(history.getByRole('listitem').first()).toContainText('v002 · Latest');
  await expect(history.getByRole('listitem').first()).toContainText('soft_fail: hands slightly cut');
  await expect(history.getByRole('listitem').first()).toContainText('from v001');
  await expect(history.getByRole('listitem').last()).toContainText('v001 · Approved');
  await expect(slot.getByText('Wider shoulders · done in v002')).toBeVisible();
  await history.getByRole('button', { name: 'Show v001' }).click();
  await expect(slot.getByRole('img', { name: 'body v001' })).toBeVisible();
  await expect(slot.getByLabel('Version', { exact: true })).toHaveValue('v001');
});

test('the version dropdown changes the card, by keyboard too, and leaves the others alone', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  const slot = page.getByRole('article', { name: 'concept/body' });
  const model = page.getByRole('article', { name: 'model/body' });
  await model.getByRole('button', { name: 'Open 3D view' }).click();
  await expect(model.getByLabel('Interactive 3D model')).toBeVisible();
  const picker = slot.getByLabel('Version', { exact: true });
  await expect(picker).toHaveValue('v002');
  await expect(picker.locator('option')).toHaveText(['v002 · Latest', 'v001 · Approved']);
  await picker.focus();
  await picker.press('ArrowDown');
  await expect(slot.getByRole('img', { name: 'body v001' })).toBeVisible();
  await expect(slot.getByRole('img', { name: 'body v002' })).toHaveCount(0);
  await expect(slot.getByRole('button', { name: /^Approve/ })).toHaveCount(0);
  await expect(slot.getByLabel('Version', { exact: true })).toBeFocused();
  await expect(model.getByLabel('Interactive 3D model')).toBeVisible();
  // One version leaves nothing to pick.
  await expect(model.getByLabel('Version', { exact: true })).toHaveCount(0);
  await expect(model.getByText('v001 · Approved')).toBeVisible();

  await page.setViewportSize({ width: 390, height: 800 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
});

test('gear tiers share one card, its dropdown, history and compare; another attack keeps its own card', async ({ page }) => {
  await newArt(page, 'smith', 'Smith');
  for (const key of ['concept/axe', 'concept/axe', 'concept/axe-t2', 'concept/battle-axe', 'animation/attack', 'animation/attack-tripo', 'animation/attack-leap']) {
    await send(page, 'smith', key);
  }
  await page.reload();
  const concept = page.getByRole('region', { name: 'Concept', exact: true });
  await expect(concept.getByRole('article')).toHaveCount(2);
  const axe = page.getByRole('article', { name: 'concept/axe', exact: true });
  await expect(axe.getByRole('img', { name: 'axe v002' })).toBeVisible();
  const picker = axe.getByLabel('Version', { exact: true });
  await expect(picker.locator('optgroup[label="Tier 1"] option')).toHaveCount(2);
  await expect(picker.locator('optgroup[label="Tier 2"] option')).toHaveCount(1);
  await axe.getByRole('button', { name: 'History (3)' }).click();
  await expect(axe.getByRole('listitem').filter({ hasText: 'Tier 2 · v001' })).toHaveCount(1);

  await axe.getByRole('button', { name: 'Compare' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare concept/axe' });
  await dialog.getByLabel('Right').selectOption('t2-v001');
  await expect(dialog.getByRole('img', { name: 'Right Tier 2 · v001' })).toHaveAttribute('src', '/art-media/rangers/smith/concept/axe-t2/v001/a.png');
  await dialog.getByRole('button', { name: 'Close' }).click();

  // Approving acts on the tier on screen.
  await picker.selectOption('t2-v001');
  await axe.getByRole('button', { name: 'Approve Tier 2 · v001' }).first().click();
  await expect(axe.getByText('Status: approved')).toBeVisible();
  await axe.getByLabel('Version', { exact: true }).selectOption('v002');
  await expect(axe.getByText('Status: review')).toBeVisible();

  const animation = page.getByRole('region', { name: 'Animation', exact: true });
  await expect(animation.getByRole('article')).toHaveCount(2);
  await expect(animation.getByRole('article', { name: 'animation/attack', exact: true })
    .locator('optgroup[label="Tripo take"]')).toHaveCount(1);
  await expect(animation.getByRole('article', { name: 'animation/attack-leap' })).toBeVisible();
});

test('views show every picture, and items without views or model keep a place to add them', async ({ page }) => {
  await newArt(page, 'mason', 'Mason');
  await send(page, 'mason', 'concept/body');
  await send(page, 'mason', 'concept/shield');
  await send(page, 'mason', 'concept/option-a');
  for (const name of ['front.png', 'back.png', 'left.png', 'right.png', 'top.png']) {
    await send(page, 'mason', 'views/body', { name, ...(name === 'front.png' ? {} : { version: 'v001' }) });
  }
  await page.reload();
  const views = page.getByRole('region', { name: 'Views', exact: true });
  await expect(views.getByRole('article')).toHaveCount(2);
  const body = views.getByRole('article', { name: 'views/body' });
  await expect(body.getByRole('img')).toHaveCount(5);
  await expect(body.getByRole('img', { name: 'body v001 back' })).toBeVisible();
  const shield = views.getByRole('article', { name: 'views/shield' });
  await expect(shield.getByText('Not made yet.')).toBeVisible();
  await expect(page.getByRole('region', { name: 'Model', exact: true }).getByRole('article', { name: 'model/shield' })).toBeVisible();
  await shield.getByText('Upload the first version').click();
  const upload = shield.getByRole('form', { name: 'Upload a new version of views/shield' });
  await upload.getByLabel('File').setInputFiles({ name: 'front.png', mimeType: 'image/png', buffer: png() });
  await upload.getByRole('button', { name: 'Upload' }).click();
  await expect(shield.getByRole('img', { name: 'shield v001' })).toBeVisible();
  await expect(shield.getByRole('button', { name: 'Approve v001' })).toBeVisible();
});

test('a newer version that failed its own check is not the one shown', async ({ page }) => {
  await page.route('**/api/art/rangers/scout', async route => {
    const response = await route.fetch();
    const art = await response.json();
    art.slots['concept/body'].versions.at(-1).verdict = { result: 'hard_fail', reason: 'extra arm' };
    await route.fulfill({ response, json: art });
  });
  await page.goto('/production/art/rangers/scout');
  const slot = page.getByRole('article', { name: 'concept/body' });
  await expect(slot.getByRole('img', { name: 'body v001' })).toBeVisible();
  await slot.getByLabel('Version', { exact: true }).selectOption('v002');
  await expect(slot.getByText('v002 failed its own check. Approved: v001.')).toBeVisible();
  await expect(slot.getByRole('button', { name: 'Approve v002' })).toHaveCount(0);
});

test('the full unit holds the assembled model once, and approving works there', async ({ page }) => {
  await newArt(page, 'warden', 'Warden');
  const full = page.getByRole('region', { name: 'Full unit' });
  await expect(full.getByText('No assembled model or character concept yet.')).toBeVisible();
  await send(page, 'warden', 'model/assembled');
  await send(page, 'warden', 'model/assembled');
  await send(page, 'warden', 'model/assembled-t2');
  await send(page, 'warden', 'concept/character');
  await page.reload();
  await expect(full.getByRole('article')).toHaveCount(2);
  await expect(page.getByRole('article', { name: 'model/assembled' })).toHaveCount(1);
  const slot = full.getByRole('article', { name: 'model/assembled' });
  await expect(slot.getByRole('img')).toHaveCount(1);
  await expect(slot.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/warden/model/assembled/v002/a.png');
  await slot.getByRole('button', { name: 'Approve v002' }).click();
  await expect(slot.getByText('Status: approved')).toBeVisible();
  await expect(slot.getByText(/waiting for review/)).toHaveCount(0);
});

test('two image versions compare side by side and with a wipe', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  const slot = page.getByRole('article', { name: 'concept/body' });
  await slot.getByRole('button', { name: 'Compare' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare concept/body' });
  await expect(dialog.getByLabel('Left')).toHaveValue('v001');
  await expect(dialog.getByLabel('Right')).toHaveValue('v002');
  await expect(dialog.getByRole('img', { name: 'Left v001' })).toBeVisible();
  await expect(dialog.getByRole('img', { name: 'Right v002' })).toBeVisible();
  await dialog.getByRole('button', { name: 'Wipe' }).click();
  const wipe = dialog.getByRole('slider', { name: 'Wipe position' });
  await wipe.fill('25');
  await expect(dialog.getByRole('img', { name: 'Right v002' })).toHaveCSS('clip-path', 'inset(0px 0px 0px 25%)');
  await dialog.getByLabel('Left').selectOption('v002');
  await expect(dialog.getByRole('img', { name: 'Left v002' })).toBeVisible();
  await dialog.getByRole('button', { name: 'Close' }).click();
  await expect(dialog).toBeHidden();
});

test('animation slots play the approved video with frame controls', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  const slot = page.getByRole('article', { name: 'animation/walk' });
  const video = slot.locator('video');
  await expect(video).toHaveAttribute('src', '/art-media/rangers/scout/animation/walk/v001/walk.mp4');
  await expect(slot.getByRole('button', { name: 'Compare' })).toBeDisabled();
  await expect.poll(() => video.evaluate(node => node.readyState)).toBeGreaterThan(0);
  await slot.getByRole('button', { name: 'Next frame' }).click();
  await expect.poll(() => video.evaluate(node => Math.round(node.currentTime * 24))).toBe(1);
  await slot.getByRole('button', { name: 'Previous frame' }).click();
  await expect.poll(() => video.evaluate(node => node.currentTime)).toBe(0);
});

test('the owner creates unit art, uploads, approves and requests a new version', async ({ page }) => {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New unit art' });
  await form.getByLabel('Race').fill('rangers');
  await form.getByLabel('Unit id').fill('sentinel');
  await form.getByLabel('Name').fill('Sentinel');
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/sentinel$/);

  const concept = page.getByRole('region', { name: 'Concept' });
  const add = concept.getByRole('form', { name: 'Add a concept slot' });
  await add.getByLabel('Slot name').fill('helmet');
  await add.getByLabel('File').setInputFiles({ name: 'helmet.png', mimeType: 'image/png', buffer: png() });
  await add.getByLabel('Note').fill('Front view');
  await add.getByRole('button', { name: 'Upload' }).click();

  const slot = page.getByRole('article', { name: 'concept/helmet' });
  await expect(slot.getByText('Status: review')).toBeVisible();
  await expect(slot.getByText('v001 · Latest')).toBeVisible();
  await slot.getByRole('button', { name: 'Approve v001' }).click();
  await expect(slot.getByText('Status: approved')).toBeVisible();
  await expect(slot.getByText('v001 · Approved')).toBeVisible();

  await slot.getByRole('button', { name: 'Request new version' }).click();
  const request = slot.getByRole('form', { name: 'Request a new version of concept/helmet' });
  await request.getByLabel('What should change?').fill('Add cheek guards');
  await request.getByRole('button', { name: 'Send request' }).click();
  await expect(slot.getByText('Status: retake')).toBeVisible();
  await expect(slot.getByText('Add cheek guards · open')).toBeVisible();

  await slot.getByText('Upload a new version').click();
  const upload = slot.getByRole('form', { name: 'Upload a new version of concept/helmet' });
  await upload.getByLabel('File').setInputFiles({ name: 'helmet.png', mimeType: 'image/png', buffer: png() });
  await upload.getByRole('button', { name: 'Upload' }).click();
  await expect(slot.getByText('Add cheek guards · done in v002')).toBeVisible();
  await expect(slot.getByText('v002 is waiting for review. Approved: v001.')).toBeVisible();

  await page.goto('/production/art');
  await expect(page.getByRole('row', { name: /^Sentinel/ }).getByRole('cell', { name: 'concept 1/1' })).toBeVisible();
});

test('a model version with a preview image still opens its 3D model', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  const slot = page.getByRole('article', { name: 'model/body' });
  await expect(slot.getByRole('img', { name: 'body v001' })).toHaveAttribute('src', '/art-media/rangers/scout/model/body/v001/sheet.png');
  await slot.getByRole('button', { name: 'Open 3D view' }).click();
  await expect(slot.getByLabel('Interactive 3D model')).toBeVisible();
  await expect(slot.getByRole('alert')).toHaveCount(0);
  await expect(slot.getByRole('link', { name: 'body.glb' })).toHaveAttribute('href', '/art-media/rangers/scout/model/body/v001/body.glb');
});

test('the unit page links to its art pipeline', async ({ page }) => {
  await page.goto('/races/rangers/units/scout');
  const panel = page.getByRole('region', { name: 'Art pipeline' });
  await expect(panel.getByText('concept 1/1')).toBeVisible();
  await expect(panel.getByRole('link', { name: 'Open the art pipeline' })).toHaveAttribute('href', '/production/art/rangers/scout');
});

test('a unit page under a catalog id finds art made under another id with the same name', async ({ page }) => {
  await page.goto('/races/rangers/units/ures');
  const panel = page.getByRole('region', { name: 'Art pipeline' });
  await expect(panel.getByText('concept 1/1')).toBeVisible();
  await expect(panel.getByRole('link', { name: 'Open the art pipeline' })).toHaveAttribute('href', '/production/art/rangers/moss-sentinel');
  await panel.getByRole('link', { name: 'Open the art pipeline' }).click();
  await expect(page.getByRole('heading', { level: 1, name: 'Moss Sentinel · Art' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Unit page' })).toHaveAttribute('href', '/races/rangers/units/ures');
});

test('starting art for a unit that already has art points to the existing one', async ({ page }) => {
  await page.goto('/production/art?race=rangers&unit=ures&name=Moss%20Sentinel&unitId=ures');
  const form = page.getByRole('form', { name: 'New unit art' });
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(form.getByRole('alert')).toContainText('Moss Sentinel already has art at rangers/moss-sentinel');
  await form.getByRole('link', { name: 'Open it' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/moss-sentinel$/);
});

test('the full unit shows the assembled model and compares it with the WBC2 original', async ({ page }) => {
  await page.goto('/production/art/rangers/moss-sentinel');
  const full = page.getByRole('region', { name: 'Full unit' });
  await expect(full.getByRole('img', { name: 'WBC2 original' })).toHaveAttribute('src', '/reference-assets/icons/units/sentinel.png');
  const assembled = full.getByRole('article', { name: 'model/assembled' });
  await expect(assembled.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/moss-sentinel/model/assembled/v001/assembled.png');
  await assembled.getByLabel('Version', { exact: true }).selectOption('t2-v001');
  await expect(assembled.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/moss-sentinel/model/assembled-t2/v001/tier2.png');
  await assembled.getByLabel('Version', { exact: true }).selectOption('v001');
  await full.getByRole('button', { name: 'Open 3D view' }).click();
  await expect(full.getByLabel('Interactive 3D model')).toBeVisible();
  await full.getByRole('button', { name: 'Compare with WBC2' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare model/assembled' });
  await expect(dialog.getByLabel('Left')).toHaveValue('WBC2');
  await expect(dialog.getByRole('img', { name: 'Left WBC2' })).toHaveAttribute('src', '/reference-assets/icons/units/sentinel.png');
  await expect(dialog.getByText('WBC2 original · Moss Sentinel (URES)')).toBeVisible();
  await dialog.getByRole('button', { name: 'Wipe' }).click();
  await expect(dialog.getByRole('img', { name: 'Right v001' })).toBeVisible();
  await dialog.getByRole('button', { name: 'Close' }).click();
  const body = page.getByRole('article', { name: 'concept/body' });
  await expect(body.getByRole('button', { name: 'Compare' })).toBeEnabled();
});

test('the owner deletes a version, a slot and the unit art after confirming', async ({ page }) => {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New unit art' });
  await form.getByLabel('Race').fill('rangers');
  await form.getByLabel('Unit id').fill('mistake');
  await form.getByLabel('Name').fill('Mistake');
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/mistake$/);
  const add = page.getByRole('region', { name: 'Concept' }).getByRole('form', { name: 'Add a concept slot' });
  await add.getByLabel('Slot name').fill('body');
  await add.getByLabel('File').setInputFiles({ name: 'a.png', mimeType: 'image/png', buffer: png() });
  await add.getByRole('button', { name: 'Upload' }).click();
  const slot = page.getByRole('article', { name: 'concept/body' });
  await slot.getByText('Upload a new version').click();
  const upload = slot.getByRole('form', { name: 'Upload a new version of concept/body' });
  await upload.getByLabel('File').setInputFiles({ name: 'b.png', mimeType: 'image/png', buffer: png() });
  await upload.getByRole('button', { name: 'Upload' }).click();
  await expect(slot.getByRole('button', { name: 'History (2)' })).toBeVisible();

  const dialogs = [];
  page.on('dialog', dialog => { dialogs.push(dialog.message()); void (dialogs.length === 1 ? dialog.dismiss() : dialog.accept()); });
  await slot.getByRole('button', { name: 'History (2)' }).click();
  await slot.getByRole('button', { name: 'Delete v001' }).click();
  await expect(slot.getByRole('button', { name: 'Delete v001' })).toBeVisible();
  await slot.getByRole('button', { name: 'Delete v001' }).click();
  await expect(slot.getByRole('button', { name: 'History (1)' })).toBeVisible();
  expect(dialogs[0]).toContain('Delete concept/body v001?');

  await slot.getByRole('button', { name: 'Delete slot' }).click();
  await expect(page.getByRole('article', { name: 'concept/body' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Delete this unit art' }).click();
  await expect(page).toHaveURL(/\/production\/art$/);
  await expect(page.getByRole('row', { name: /Mistake/ })).toHaveCount(0);
});

test('an animation version with a contact sheet plays the video as its main file', async ({ page }) => {
  await page.goto('/production/art/rangers/moss-sentinel');
  const slot = page.getByRole('article', { name: 'animation/attack' });
  await expect(slot.locator('video')).toHaveAttribute('src', '/art-media/rangers/moss-sentinel/animation/attack/v001/attack.mp4');
  await expect(slot.getByRole('link', { name: 'sheet.png' })).toHaveAttribute('href', '/art-media/rangers/moss-sentinel/animation/attack/v001/sheet.png');
});
