import { expect, test } from './hub-fixture.js';

test('the main menu opens every Hub section', async ({ page }) => {
  await page.goto('/');
  const menu = page.getByRole('navigation', { name: 'Main navigation' });
  const main = page.getByRole('main');
  await expect(main.getByRole('heading', { name: 'Warlords Hub' })).toBeVisible();

  for (const name of ['Vision', 'Decisions', 'Races', 'Heroes', 'Magic', 'World', 'Systems', 'Tasks', 'Feedback inbox', 'Playtests', 'Assets', 'Design guide', 'Reference: WBC2']) {
    const link = menu.getByRole('link', { name, exact: true });
    await link.click();
    await expect(main.getByRole('heading', { name, exact: true, level: 1 })).toBeVisible();
    await expect(link).toHaveAttribute('aria-current', 'page');
  }
});
