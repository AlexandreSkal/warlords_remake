import { expect, test } from './hub-fixture.js';

test.use({ viewport: { width: 360, height: 640 } });

async function fitsPhone(page) {
  expect(await page.evaluate(() =>
    document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);
}

test('a recorded decision links to its question and the guide shows it as decided', async ({ page }) => {
  await page.goto('/design/decisions');
  const main = page.getByRole('main');
  await expect(main.getByRole('link', { name: 'Patrol radius settled' })).toBeVisible();
  await fitsPhone(page);
  await main.getByRole('link', { name: 'Patrol radius settled' }).click();
  await expect(main.getByRole('heading', { name: 'Patrol radius settled' })).toBeVisible();
  await fitsPhone(page);
  const question = main.getByRole('link', { name: 'Patrol rules · Patrol radius' });
  await expect(question).toHaveAttribute('href', '/guide/patrol-rules#section-patrol-radius');
  await question.click();
  const badge = main.getByRole('link', { name: 'Decided: Patrol radius settled' });
  await expect(badge).toHaveAttribute('href', '/design/decisions/patrol-radius');
  await fitsPhone(page);
});

test('vision shows the decided match length and links to its research', async ({ page }) => {
  await page.goto('/design/vision');
  const vision = page.getByRole('main');
  const length = vision.getByRole('region', { name: 'Target match length' });
  await expect(length.getByText('25 minutes per skirmish.')).toBeVisible();
  await expect(length.getByRole('link', { name: 'Core gameplay loop' })).toHaveAttribute('href', '/guide/core-loop');
  await expect(vision.getByRole('region', { name: 'Pillars' }).getByText('Decision pending.')).toBeVisible();
  await fitsPhone(page);
});

test('the guide marks each listed question and links recorded decisions', async ({ page }) => {
  await page.goto('/design/decisions/target-match-length');
  const main = page.getByRole('main');
  await main.getByRole('link', { name: /How long does a skirmish last/ }).click();
  await expect(page).toHaveURL(/\/guide\/core-loop#question-open-questions-1$/);
  await expect(main.getByRole('listitem').filter({ hasText: 'How long does a skirmish last?' })
    .getByRole('link', { name: 'Decided: Skirmish length' })).toBeVisible();
  await expect(main.getByRole('listitem').filter({ hasText: 'When do reinforcements arrive?' })
    .getByText('Open', { exact: true })).toBeVisible();
});
