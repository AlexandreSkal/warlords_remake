import { expect, test } from './hub-fixture.js';
import { newArt, send } from './art-helpers.js';

const unitPage = '/production/art/rangers/scout';
const sections = ['Concept', 'Views', 'Model', 'Rig', 'Animation', 'Art steps'];

test('the large sections start closed and Go to the card opens the right one', async ({ page }) => {
  await page.goto(unitPage);
  await expect(page.getByRole('region', { name: 'Full unit' })).toBeVisible();
  for (const name of sections) {
    await expect(page.getByRole('region', { name, exact: true }).getByRole('button', { name })).toHaveAttribute('aria-expanded', 'false');
  }
  await expect(page.getByRole('article')).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'Art steps' })).toContainText('0 of 10');
  await expect(page.getByRole('region', { name: 'Art steps' }).getByRole('listitem')).toHaveCount(0);

  const model = page.getByRole('region', { name: 'Model', exact: true });
  await model.getByRole('button', { name: 'Model' }).press('Enter');
  await expect(model.getByRole('article', { name: 'model/body' })).toBeVisible();
  await model.getByRole('button', { name: /^Model/ }).click();
  await expect(page.getByRole('article')).toHaveCount(0);

  await page.getByRole('button', { name: 'Open all' }).click();
  for (const name of sections) {
    await expect(page.getByRole('region', { name, exact: true }).getByRole('button', { expanded: true })).toBeVisible();
  }
  await page.getByRole('button', { name: 'Close all' }).click();
  await expect(page.getByRole('article')).toHaveCount(0);
});

test('Go to the card opens the concept, and a section stays open after a change', async ({ page }) => {
  await newArt(page, 'steps-a', 'Steps A');
  await send(page, 'steps-a', 'concept/character');
  await page.reload();
  await page.getByRole('group', { name: 'Concept' }).getByRole('button', { name: 'Go to the card' }).click();
  const card = page.getByRole('article', { name: 'concept/character' });
  await expect(card).toBeFocused();
  await expect(card).toBeInViewport();
  await expect(page.getByRole('region', { name: 'Views', exact: true }).getByRole('button', { name: 'Views' })).toHaveAttribute('aria-expanded', 'false');
  await card.getByRole('button', { name: 'Approve v001' }).click();
  await expect(card.getByRole('heading', { name: 'v001 · Approved' })).toBeVisible();
});

test('the checklist closes the page, marks steps in order and undoes them; the overview counts them', async ({ page }) => {
  await newArt(page, 'steps-b', 'Steps B');
  const checklist = page.getByRole('region', { name: 'Art steps' });
  const items = checklist.getByRole('listitem');
  await expect(checklist).toContainText('0 of 10');
  await expect(items).toHaveCount(10);
  expect(await page.evaluate(() => [...document.querySelectorAll('section.panel')].at(-1).getAttribute('aria-label'))).toBe('Art steps');
  await expect(items.first()).toContainText('Still needs: concept/option-*: 0 of 3');
  await expect(checklist.getByRole('button', { name: 'Mark Three options as done' })).toBeDisabled();

  for (const name of ['a', 'b', 'c']) await send(page, 'steps-b', 'concept/option-' + name);
  await page.reload();
  const full = page.getByRole('region', { name: 'Full unit' });
  await expect(full).toContainText('0 of 10 art steps · Next: Three options');
  await full.getByRole('button', { name: 'See the steps' }).click();
  await expect(checklist).toBeFocused();
  await expect(items).toHaveCount(10);
  await checklist.getByRole('button', { name: 'Mark Three options as done' }).click();
  await expect(checklist).toContainText('1 of 10');
  await expect(items.first()).toContainText('Done');
  await expect(checklist).toBeFocused();

  await page.goto('/production/art');
  await expect(page.getByRole('row', { name: /Steps B/ })).toContainText('1 of 10');
  await expect(page.getByRole('row', { name: /Steps B/ })).toContainText('Next: Concept');

  await page.goto('/production/art/rangers/steps-b');
  await checklist.getByRole('button', { name: /^Art steps/ }).click();
  await checklist.getByRole('button', { name: 'Undo Three options' }).click();
  await expect(checklist).toContainText('0 of 10');
});

test('an upload in a card updates what the next step needs', async ({ page }) => {
  await newArt(page, 'steps-c', 'Steps C');
  const checklist = page.getByRole('region', { name: 'Art steps' });
  const form = page.getByRole('form', { name: 'Add a concept slot' });
  await form.getByLabel('Slot name').fill('option-a');
  await form.getByLabel('File').setInputFiles({ name: 'a.png', mimeType: 'image/png', buffer: Buffer.from('89504e47', 'hex') });
  await form.getByRole('button', { name: 'Upload' }).click();
  await expect(checklist).toContainText('concept/option-*: 1 of 3');
});

test('a phone shows the checklist without sideways scrolling', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto(unitPage);
  await page.getByRole('button', { name: 'See the steps' }).click();
  await expect(page.getByRole('region', { name: 'Art steps' }).getByRole('listitem')).toHaveCount(10);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
});

test('a building has its own steps and no rig, and its named options show their names (T173)', async ({ page }) => {
  await page.goto('/production/art');
  await page.evaluate(async () => {
    const response = await fetch('/api/art', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ race: 'rangers', unit: 'tree-hall', name: 'Tree Hall', kind: 'building' }) });
    if (!response.ok) throw new Error(await response.text());
  });
  await send(page, 'tree-hall', 'concept/option-a', { title: 'Barro e Ferro' });
  await send(page, 'tree-hall', 'concept/option-b', { title: 'Pedreira' });
  await send(page, 'tree-hall', 'concept/stage-1', { title: 'Foundation' });
  await page.goto('/production/art/rangers/tree-hall');
  await expect(page.getByRole('region', { name: 'Full unit' })).toContainText('0 of 8 art steps');
  await expect(page.getByRole('region', { name: 'Rig', exact: true })).toHaveCount(0);
  await page.getByRole('button', { name: 'Open all' }).click();
  const card = page.getByRole('article', { name: 'concept/character' });
  await expect(card.getByLabel('Version', { exact: true }).locator('option'))
    .toHaveText(['B · Pedreira · VB01 · Latest', 'A · Barro e Ferro · VA01 · In review']);
  await expect(page.getByRole('article', { name: 'concept/stage-1' }).getByRole('heading', { name: 'Foundation' })).toBeVisible();
  await expect(page.getByRole('article', { name: 'views/stage-1' })).toContainText('Not made yet.');
  await card.getByRole('button', { name: 'Compare' }).click();
  const dialog = page.getByRole('dialog', { name: 'Compare concept/character' });
  await expect(dialog.getByLabel('Left').locator('option').filter({ hasText: 'A · Barro e Ferro' })).toHaveCount(1);

  await page.goto('/production/art/compare?item=rangers/buildings/tree-hall/concept&item=rangers/buildings/tree-hall/concept/concept/option-a/v001/a.png');
  const items = page.getByRole('dialog', { name: 'Art compare' }).getByRole('group', { name: /^Item \d$/ });
  await expect(items.nth(0)).toContainText('B · Pedreira');
  await expect(items.nth(1)).toContainText('A · Barro e Ferro');
  await expect(items.nth(1).getByRole('img')).toBeVisible();
});
