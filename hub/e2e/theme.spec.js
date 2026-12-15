import { expect, test } from './hub-fixture.js';

test('the header logo links home and navigation and tiles have decorative icons', async ({ page, request }) => {
  await page.goto('/world');
  const logo = page.locator('header a[href="/"] img');
  await expect(logo).toBeVisible();
  await expect(logo).toHaveJSProperty('complete', true);
  expect(await logo.evaluate(img => img.naturalWidth)).toBeGreaterThan(0);
  await logo.click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.locator('#hub-nav a, #hub-nav button')).not.toHaveCount(0);
  await expect.poll(() => page.locator('#hub-nav a, #hub-nav button')
    .evaluateAll(nodes => nodes.filter(node => !node.querySelector('svg[aria-hidden="true"]')).length)).toBe(0);
  await expect(page.locator('main .card svg[aria-hidden="true"]')).toHaveCount(3);
  const drawings = await page.locator('#hub-nav svg use, main .card svg use')
    .evaluateAll(nodes => [...new Set(nodes.map(node => node.getAttribute('href')))]);
  for (const drawing of drawings) {
    expect(drawing).toMatch(/^\/icons\/[a-z-]+\.svg#icon$/);
    const response = await request.get(drawing.split('#')[0]);
    expect(response.ok(), drawing).toBe(true);
    expect(response.headers()['content-type']).toContain('image/svg+xml');
  }
  await expect.poll(() => page.locator('main .card svg use').first()
    .evaluate(icon => icon.getBBox().width)).toBeGreaterThan(0);
});

test('body and visible navigation text meet WCAG AA contrast', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('#hub-nav [aria-current="page"]')).toHaveText('Home');
  const samples = await page.locator('body, #hub-nav a:visible, #hub-nav button:visible, input[placeholder]:visible').evaluateAll(nodes => {
    function channels(color) {
      return color.match(/[\d.]+/g).map(Number);
    }
    function luminance(rgb) {
      return rgb.slice(0, 3).map(value => value / 255)
        .map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4)
        .reduce((sum, value, i) => sum + value * [0.2126, 0.7152, 0.0722][i], 0);
    }
    return nodes.map(node => {
      let background = node;
      while (channels(getComputedStyle(background).backgroundColor)[3] === 0) background = background.parentElement;
      const pseudo = node.matches('input[placeholder]') ? '::placeholder' : null;
      const foreground = luminance(channels(getComputedStyle(node, pseudo).color));
      const backdrop = luminance(channels(getComputedStyle(background).backgroundColor));
      return { name: node.textContent.trim() || node.placeholder || node.tagName,
        ratio: (Math.max(foreground, backdrop) + 0.05) / (Math.min(foreground, backdrop) + 0.05) };
    });
  });
  for (const { name, ratio } of samples) expect(ratio, name).toBeGreaterThanOrEqual(4.5);
});
