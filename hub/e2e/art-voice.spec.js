import { expect, test } from './hub-fixture.js';
import { newArt, openSections, send } from './art-helpers.js';

test('a voice line plays in its card, with the WBC2 original under it', async ({ page }) => {
  await newArt(page, 'voice-lord', 'Voice Lord');
  await send(page, 'voice-lord', 'voice/select-1', { name: 'select-1.wav', note: 'Aye, lad?' });
  await send(page, 'voice-lord', 'voice/select-1', { name: 'wbc2-original.wav', version: 'v001' });
  await page.goto('/production/art/rangers/voice-lord');
  await openSections(page);
  const card = page.getByRole('region', { name: 'Voice' }).getByRole('article', { name: 'voice/select-1' });
  await expect(card.locator('audio')).toHaveCount(2);
  await expect(card.locator('figcaption')).toHaveText(['Warlords', 'WBC2 original']);
  await expect(card.locator('audio').first()).toHaveAttribute('src', /voice\/select-1\/v001\/select-1\.wav$/);
  await expect(card.getByText('Aye, lad?')).toBeVisible();
  await expect(card.getByRole('button', { name: 'Approve v001' })).toBeVisible();
});
