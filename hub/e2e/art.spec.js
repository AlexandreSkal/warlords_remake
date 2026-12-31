import { expect, test } from './hub-fixture.js';
import { newArt, png, send, openSections } from './art-helpers.js';

test('the overview lists unit art with progress and links to the unit page', async ({ page }) => {
  await page.goto('/production/art');
  await expect(page.getByRole('heading', { level: 1, name: 'Art pipeline' })).toBeVisible();
  await expect(page.getByRole('navigation').getByRole('link', { name: 'Art pipeline' })).toHaveAttribute('aria-current', 'page');
  const row = page.getByRole('row', { name: /Scout/ });
  await expect(row.getByRole('cell', { name: 'concept 1/1' })).toBeVisible();
  await expect(row.getByRole('cell', { name: 'animation 1/1' })).toBeVisible();
  await expect(row.getByRole('img', { name: 'Scout cover' })).toHaveAttribute('src', '/art-media/rangers/scout/concept/body/v001/body.png');
  await expect(row.getByRole('img', { name: 'Scout cover' })).toHaveAttribute('srcset', /w=160\b/);
  await row.getByRole('link', { name: 'Scout' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/scout$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Scout · Art' })).toBeVisible();
});

test('a card shows the latest version, says which is approved and links to its genealogy', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  await openSections(page);
  const slot = page.getByRole('article', { name: 'views/body' });
  await expect(slot.getByText('Status: review')).toBeVisible();
  await expect(slot.getByRole('img', { name: 'body v002' })).toBeVisible();
  await expect(slot.getByRole('img')).toHaveCount(1);
  await expect(slot.getByText('Approved: v001')).toBeVisible();
  await expect(slot.getByRole('button', { name: 'Approve v002' })).toBeVisible();
  await expect(slot.getByRole('form', { name: 'Request a new version of concept/body' })).toBeHidden();
  await expect(slot.getByRole('form', { name: 'Upload a new version of concept/body' })).toBeHidden();
  await slot.getByRole('button', { name: 'Request new version' }).click();
  await expect(slot.getByRole('form', { name: 'Request a new version of concept/body' })).toBeVisible();
  await slot.getByText('Upload or delete').click();
  await expect(slot.getByRole('form', { name: 'Upload a new version of concept/body' })).toBeVisible();
  await expect(slot.getByRole('button', { name: /History/ })).toHaveCount(0);
  await slot.getByRole('link', { name: 'Genealogy (2)' }).click();
  await expect(page).toHaveURL(/\/rangers\/scout\/tree\?at=concept\/body@v002$/);
});

test('a card keeps to one short line; Details holds the rest, sorted and in plain words', async ({ page }) => {
  await page.route('**/api/art/rangers/scout', async route => {
    const response = await route.fetch();
    const art = await response.json();
    Object.assign(art.slots['concept/body'].versions.at(-1), {
      note: 'Hood down, wider shoulders (T129); made after the first round',
      tool: { provider: 'OpenAI ImageGen', references: ['WBC2 portrait'], prompt: 'a scout in a green hood', job: 'job-77' },
    });
    await route.fulfill({ response, json: art });
  });
  await page.goto('/production/art/rangers/scout');
  await openSections(page);
  const slot = page.getByRole('article', { name: 'views/body' });
  await expect(slot.getByText('Hood down, wider shoulders', { exact: true })).toBeVisible();
  for (const hidden of [/OpenAI/, /soft_fail/, /hands slightly cut/, /T129/, /job-77/, /green hood/, /claude/]) {
    await expect(slot.getByText(hidden)).toHaveCount(0);
  }
  await slot.getByRole('button', { name: 'Details' }).click();
  const dialog = page.getByRole('dialog', { name: 'Details of concept/body v002' });
  await expect(dialog.getByRole('heading', { level: 3 })).toHaveText(
    ['About', 'Inspiration and origin', 'Usable, with points to watch', 'Requests', 'Files', 'How it was made']);
  await expect(dialog.getByText('Hood down, wider shoulders (T129); made after the first round')).toBeVisible();
  await expect(dialog.getByText('WBC2 portrait')).toBeVisible();
  await expect(dialog.getByText('hands slightly cut')).toBeVisible();
  await expect(dialog.getByText('Wider shoulders · done in v002')).toBeVisible();
  await expect(dialog.getByRole('link', { name: 'body.png' })).toHaveAttribute('href', '/art-media/rangers/scout/concept/body/v002/body.png');
  await expect(dialog.getByText('a scout in a green hood')).toBeHidden();
  await dialog.getByText('Prompt', { exact: true }).click();
  await expect(dialog.getByText('a scout in a green hood')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(slot.getByRole('button', { name: 'Details' })).toBeFocused();
});

test('the version dropdown changes the card, by keyboard too, and leaves the others alone', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  await openSections(page);
  const slot = page.getByRole('article', { name: 'views/body' });
  const model = page.getByRole('article', { name: 'model/body' });
  await model.getByText('Upload or delete').click();
  const picker = slot.getByLabel('Version', { exact: true });
  await expect(picker).toHaveValue('v002');
  await expect(picker.locator('option')).toHaveText(['v002 · Latest', 'v001 · Approved']);
  await picker.focus();
  await picker.press('ArrowDown');
  await expect(slot.getByRole('img', { name: 'body v001' })).toBeVisible();
  await expect(slot.getByRole('img', { name: 'body v002' })).toHaveCount(0);
  await expect(slot.getByRole('button', { name: /^Approve/ })).toHaveCount(0);
  await expect(slot.getByLabel('Version', { exact: true })).toBeFocused();
  await expect(model.getByRole('button', { name: 'Delete slot' })).toBeVisible();
  // One version leaves nothing to pick.
  await expect(model.getByLabel('Version', { exact: true })).toHaveCount(0);
  await expect(model.getByText('v001 · Approved')).toBeVisible();

  await page.setViewportSize({ width: 390, height: 800 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
});

test('gear tiers share one card, its dropdown and compare; another attack keeps its own card', async ({ page }) => {
  await newArt(page, 'smith', 'Smith');
  for (const key of ['concept/axe', 'concept/axe', 'concept/axe-t2', 'concept/battle-axe', 'animation/attack', 'animation/attack-tripo', 'animation/attack-leap']) {
    await send(page, 'smith', key);
  }
  await page.reload();
  await openSections(page);
  const concept = page.getByRole('region', { name: 'Concept', exact: true });
  await expect(concept.getByRole('article')).toHaveCount(2);
  const axe = page.getByRole('article', { name: 'concept/axe', exact: true });
  await expect(axe.getByRole('img', { name: 'axe v002' })).toBeVisible();
  const picker = axe.getByLabel('Version', { exact: true });
  await expect(picker.locator('optgroup[label="Tier 1"] option')).toHaveCount(2);
  await expect(picker.locator('optgroup[label="Tier 2"] option')).toHaveCount(1);
  await expect(axe.getByRole('link', { name: 'Genealogy (3)' })).toBeVisible();

  await axe.getByRole('button', { name: 'Compare' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare concept/axe' });
  await dialog.getByLabel('Right').selectOption('t2-v001');
  await expect(dialog.getByRole('img', { name: 'Right Tier 2 · v001' })).toHaveAttribute('src', '/art-media/rangers/smith/concept/axe-t2/v001/a.png');
  await dialog.getByRole('button', { name: 'Close' }).click();

  // Approving acts on the tier on screen.
  await picker.selectOption('t2-v001');
  await axe.getByRole('button', { name: 'Approve Tier 2 · v001' }).click();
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
  await openSections(page);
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
  await openSections(page);
  const slot = page.getByRole('article', { name: 'views/body' });
  await expect(slot.getByRole('img', { name: 'body v001' })).toBeVisible();
  await slot.getByLabel('Version', { exact: true }).selectOption('v002');
  await expect(slot.getByLabel('Version', { exact: true }).locator('option:checked')).toHaveText('v002 · Failed its own check');
  await page.setViewportSize({ width: 390, height: 800 });
  expect(await page.evaluate(() => Math.max(...[...document.querySelectorAll('article *')].map(node => node.getBoundingClientRect().right)) - innerWidth)).toBeLessThanOrEqual(0);
  await expect(slot.getByRole('button', { name: 'Approve v002' })).toHaveCount(0);
});

test('the full unit sums up the concept and the 3D, each with its in-game picture; the cards are below', async ({ page }) => {
  await newArt(page, 'warden', 'Warden');
  const full = page.getByRole('region', { name: 'Full unit' });
  await expect(full.getByText('Not made yet.')).toHaveCount(2);
  await send(page, 'warden', 'concept/character', { name: 'sheet.png' });
  await send(page, 'warden', 'concept/character', { name: 'in-game.png', version: 'v001' });
  await send(page, 'warden', 'model/assembled');
  await send(page, 'warden', 'model/assembled');
  await send(page, 'warden', 'model/assembled-t2');
  await page.reload();
  await openSections(page);
  await expect(full.getByRole('article')).toHaveCount(0);
  const concept = full.getByRole('group', { name: 'Concept' });
  await expect(concept.getByRole('img')).toHaveCount(2);
  await expect(concept.getByRole('img', { name: 'Concept v001', exact: true })).toHaveAttribute('src', /concept\/character\/v001\/sheet\.png$/);
  await expect(concept.getByRole('img', { name: 'Concept v001 in game' })).toHaveAttribute('src', /concept\/character\/v001\/in-game\.png$/);
  const model = full.getByRole('group', { name: '3D' });
  await expect(model.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/warden/model/assembled/v002/a.png');
  await expect(model.getByText('In-game picture not made yet.')).toBeVisible();

  await model.getByRole('button', { name: 'Go to the card' }).click();
  const slot = page.getByRole('region', { name: 'Model', exact: true }).getByRole('article', { name: 'model/assembled' });
  await expect(slot).toBeFocused();
  await expect(slot).toBeInViewport();
  await slot.getByRole('button', { name: 'Approve v002' }).click();
  await expect(slot.getByText('Status: approved')).toBeVisible();
});

test('every whole-unit concept is in one card, the T-pose is in Views, and the approved concept leads', async ({ page }) => {
  await newArt(page, 'herald', 'Herald');
  await send(page, 'herald', 'concept/body');
  await send(page, 'herald', 'concept/axe');
  await send(page, 'herald', 'concept/character');
  await send(page, 'herald', 'concept/option-a');
  await send(page, 'herald', 'concept/option-a1');
  await send(page, 'herald', 'concept/option-b');
  await page.reload();
  await openSections(page);
  const section = page.getByRole('region', { name: 'Concept', exact: true });
  await expect(section.getByRole('article')).toHaveCount(2);
  await expect(section.getByRole('article').first()).toHaveAttribute('aria-label', 'concept/character');
  const card = section.getByRole('article', { name: 'concept/character' });
  const picker = card.getByLabel('Version', { exact: true });
  await expect(picker.locator('option')).toHaveText(
    ['v001 · Latest', 'Option B · VB01 · In review', 'Option A1 · VA02 · In review', 'Option A · VA01 · In review']);
  // The character is made from the chosen option, so it leads even when an option is newer.
  await expect(picker).toHaveValue('v001');
  await picker.selectOption('option-a-v001');
  await card.getByRole('button', { name: 'Approve Option A · VA01' }).click();
  await expect(card.getByText('Status: approved')).toBeVisible();
  await page.reload();
  await openSections(page);
  await expect(picker).toHaveValue('option-a-v001');
  await expect(card.getByText('Newer: v001')).toBeVisible();
  await expect(page.getByRole('region', { name: 'Full unit' }).getByRole('img', { name: 'Concept Option A · VA01' })).toBeVisible();

  const body = page.getByRole('region', { name: 'Views', exact: true }).getByRole('article', { name: 'views/body' });
  await expect(body.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/herald/concept/body/v001/a.png');
  await send(page, 'herald', 'views/body', { name: 'front.png' });
  await page.reload();
  await openSections(page);
  await expect(body.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/herald/views/body/v001/front.png');
  await body.getByLabel('Version', { exact: true }).selectOption('pose-v001');
  await body.getByRole('button', { name: 'Approve T-pose · v001' }).click();
  await expect(body.getByText('Status: approved')).toBeVisible();
});

test('a card shows the sheet and the in-game picture apart, and only where one belongs', async ({ page }) => {
  await newArt(page, 'piper', 'Piper');
  await send(page, 'piper', 'concept/option-a', { name: 'in-game.png' });
  await send(page, 'piper', 'concept/option-a', { name: 'sheet.png', version: 'v001' });
  await send(page, 'piper', 'model/assembled');
  await send(page, 'piper', 'model/axe');
  await page.reload();
  await openSections(page);
  const card = page.getByRole('article', { name: 'concept/character' });
  await expect(card.locator('figure')).toHaveCount(2);
  await expect(card.locator('figcaption')).toHaveText(['Concept', 'In game']);
  await expect(card.locator('figure').first().getByRole('img')).toHaveAttribute('src', /sheet\.png$/);
  await expect(page.getByRole('article', { name: 'model/assembled' }).getByText('In-game picture not made yet.')).toBeVisible();
  await expect(page.getByRole('article', { name: 'model/axe' }).getByText('In-game picture not made yet.')).toHaveCount(0);
});

test('two image versions compare side by side and with a wipe', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  await openSections(page);
  const slot = page.getByRole('article', { name: 'views/body' });
  await slot.getByRole('button', { name: 'Compare' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare views/body' });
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
  await openSections(page);
  const slot = page.getByRole('article', { name: 'animation/walk' });
  const video = slot.locator('video');
  await expect(video).toHaveAttribute('src', '/art-media/rangers/scout/animation/walk/v001/walk.mp4');
  await expect(slot.getByRole('button', { name: 'Compare' })).toBeDisabled();
  // Nothing of the film is loaded before someone wants it (T174).
  expect(await video.evaluate(node => node.readyState)).toBe(0);
  await slot.getByRole('button', { name: 'Next frame' }).click();
  await expect.poll(() => video.evaluate(node => Math.round(node.currentTime * 24))).toBe(1);
  await slot.getByRole('button', { name: 'Previous frame' }).click();
  await expect.poll(() => video.evaluate(node => node.currentTime)).toBe(0);
});

test('the owner creates unit art, uploads, approves and requests a new version', async ({ page }) => {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New art' });
  await form.getByLabel('Race').fill('rangers');
  await form.getByLabel('Id', { exact: true }).fill('sentinel');
  await form.getByLabel('Name').fill('Sentinel');
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/sentinel$/);
  await openSections(page);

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
  await expect(slot.getByText('Requested: Add cheek guards')).toBeVisible();

  await slot.getByText('Upload or delete').click();
  const upload = slot.getByRole('form', { name: 'Upload a new version of concept/helmet' });
  await upload.getByLabel('File').setInputFiles({ name: 'helmet.png', mimeType: 'image/png', buffer: png() });
  await upload.getByRole('button', { name: 'Upload' }).click();
  await expect(slot.getByText('Add cheek guards')).toHaveCount(0);
  await expect(slot.getByText('Approved: v001')).toBeVisible();

  await page.goto('/production/art');
  await expect(page.getByRole('row', { name: /^Sentinel/ }).getByRole('cell', { name: 'concept 1/1' })).toBeVisible();
});

test('a model version with a preview image still opens its 3D model', async ({ page }) => {
  await page.goto('/production/art/rangers/scout');
  await openSections(page);
  const slot = page.getByRole('article', { name: 'model/body' });
  await expect(slot.getByRole('img', { name: 'body v001' })).toHaveAttribute('src', '/art-media/rangers/scout/model/body/v001/sheet.png');
  await slot.getByRole('button', { name: 'Open 3D view' }).click();
  const view = page.getByRole('dialog', { name: '3D view of body v001' });
  await expect(view.getByLabel('Interactive 3D model')).toBeVisible();
  await expect(view.getByRole('alert')).toHaveCount(0);
  await view.getByRole('button', { name: 'Close' }).click();
  await slot.getByRole('button', { name: 'Details' }).click();
  await expect(page.getByRole('dialog').getByRole('link', { name: 'body.glb' })).toHaveAttribute('href', '/art-media/rangers/scout/model/body/v001/body.glb');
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
  const form = page.getByRole('form', { name: 'New art' });
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(form.getByRole('alert')).toContainText('Moss Sentinel already has art at rangers/moss-sentinel');
  await form.getByRole('link', { name: 'Open it' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/moss-sentinel$/);
});

test('the full unit shows the assembled model and compares it with the WBC2 original', async ({ page }) => {
  await page.goto('/production/art/rangers/moss-sentinel');
  await openSections(page);
  const full = page.getByRole('region', { name: 'Full unit' });
  await expect(full.getByRole('img', { name: 'WBC2 original' })).toHaveAttribute('src', '/reference-assets/icons/units/sentinel.png');
  const assembled = page.getByRole('article', { name: 'model/assembled' });
  await expect(assembled.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/moss-sentinel/model/assembled/v001/assembled.png');
  await assembled.getByLabel('Version', { exact: true }).selectOption('t2-v001');
  await expect(assembled.getByRole('img')).toHaveAttribute('src', '/art-media/rangers/moss-sentinel/model/assembled-t2/v001/tier2.png');
  await assembled.getByLabel('Version', { exact: true }).selectOption('v001');
  await full.getByRole('button', { name: 'Open 3D view' }).click();
  const view = page.getByRole('dialog', { name: '3D view of 3D v001' });
  await expect(view.getByLabel('Interactive 3D model')).toBeVisible();
  await view.getByRole('button', { name: 'Close' }).click();
  await full.getByRole('button', { name: 'Compare with WBC2' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare model/assembled' });
  await expect(dialog.getByLabel('Left')).toHaveValue('WBC2');
  await expect(dialog.getByRole('img', { name: 'Left WBC2' })).toHaveAttribute('src', '/reference-assets/sheets/rangers/moss-sentinel-portrait.png');
  await expect(dialog.getByText('WBC2 original · Moss Sentinel (URES)')).toBeVisible();
  await expect(dialog.getByLabel('Interactive 3D model')).toBeVisible();
  await dialog.getByLabel('What to compare').selectOption({ label: 'Picture' });
  await dialog.getByRole('button', { name: 'Wipe' }).click();
  await expect(dialog.getByRole('img', { name: 'Right v001' })).toBeVisible();
  await dialog.getByRole('button', { name: 'Close' }).click();
  const body = page.getByRole('article', { name: 'views/body' });
  await expect(body.getByRole('button', { name: 'Compare' })).toBeEnabled();
});

test('the owner deletes a slot and the unit art after confirming', async ({ page }) => {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New art' });
  await form.getByLabel('Race').fill('rangers');
  await form.getByLabel('Id', { exact: true }).fill('mistake');
  await form.getByLabel('Name').fill('Mistake');
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(page).toHaveURL(/\/production\/art\/rangers\/mistake$/);
  await openSections(page);
  const add = page.getByRole('region', { name: 'Concept' }).getByRole('form', { name: 'Add a concept slot' });
  await add.getByLabel('Slot name').fill('body');
  await add.getByLabel('File').setInputFiles({ name: 'a.png', mimeType: 'image/png', buffer: png() });
  await add.getByRole('button', { name: 'Upload' }).click();
  const slot = page.getByRole('article', { name: 'views/body' });
  await slot.getByText('Upload or delete').click();
  const upload = slot.getByRole('form', { name: 'Upload a new version of concept/body' });
  await upload.getByLabel('File').setInputFiles({ name: 'b.png', mimeType: 'image/png', buffer: png() });
  await upload.getByRole('button', { name: 'Upload' }).click();
  await expect(slot.getByRole('link', { name: 'Genealogy (2)' })).toBeVisible();

  const dialogs = [];
  page.on('dialog', dialog => { dialogs.push(dialog.message()); void (dialogs.length === 1 ? dialog.dismiss() : dialog.accept()); });
  await expect(slot.getByRole('button', { name: 'Delete slot' })).toBeHidden();
  await slot.getByText('Upload or delete').click();
  await slot.getByRole('button', { name: 'Delete slot' }).click();
  await expect(slot).toBeVisible();
  expect(dialogs[0]).toContain('Delete the slot concept/body and its 2 version(s)?');
  await slot.getByRole('button', { name: 'Delete slot' }).click();
  await expect(page.getByRole('article', { name: 'views/body' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Delete this unit art' }).click();
  await expect(page).toHaveURL(/\/production\/art$/);
  await expect(page.getByRole('row', { name: /Mistake/ })).toHaveCount(0);
});

test('an animation version with a contact sheet plays the video as its main file', async ({ page }) => {
  await page.goto('/production/art/rangers/moss-sentinel');
  await openSections(page);
  const slot = page.getByRole('article', { name: 'animation/attack' });
  await expect(slot.locator('video')).toHaveAttribute('src', '/art-media/rangers/moss-sentinel/animation/attack/v001/attack.mp4');
  await slot.getByRole('button', { name: 'Details' }).click();
  await expect(page.getByRole('dialog').getByRole('link', { name: 'sheet.png' })).toHaveAttribute('href', '/art-media/rangers/moss-sentinel/animation/attack/v001/sheet.png');
});
