import { expect } from './hub-fixture.js';

export const png = () => Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');

// The large sections of a unit page start closed (T155).
export const openSections = page => page.getByRole('button', { name: 'Open all' }).click();

// Creates unit art and leaves the page open on it.
export async function newArt(page, unit, name) {
  await page.goto('/production/art');
  const form = page.getByRole('form', { name: 'New art' });
  await form.getByLabel('Race').fill('rangers');
  await form.getByLabel('Id', { exact: true }).fill(unit);
  await form.getByLabel('Name').fill(name);
  await form.getByRole('button', { name: 'Create' }).click();
  await expect(page).toHaveURL(new RegExp('/production/art/rangers/' + unit + '$'));
  await openSections(page);
}

export async function send(page, unit, key, query = {}) {
  await page.evaluate(async ([path, data]) => {
    const bytes = Uint8Array.from(atob(data), char => char.charCodeAt(0));
    const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: bytes });
    if (!response.ok) throw new Error(await response.text());
  }, ['/api/art/rangers/' + unit + '/' + key + '/files?' + new URLSearchParams(Object.entries({ name: 'a.png', ...query })
    .flatMap(([key, value]) => [value].flat().map(entry => [key, entry]))), png().toString('base64')]);
}
