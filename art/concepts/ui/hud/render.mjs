// Draws every proposal in every state: node render.mjs <folder>. Playwright comes from hub/node_modules.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium } = createRequire(process.env.HUB ?? new URL('../../../../hub/', import.meta.url))('playwright');
const out = process.argv[2] ?? '.';
mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
await Promise.all(['a', 'b', 'c'].flatMap(p => ['hero', 'army', 'citadel', 'build', 'spells'].map(async s => {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto(new URL(`mock.html?p=${p}&s=${s}`, import.meta.url).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: `${out}/${p}-${s}.jpg`, quality: 88, type: 'jpeg' });
  console.log(p, s, (await page.evaluate('covered()')).toFixed(1) + '%', JSON.stringify(await page.evaluate('spill()')));
})));
await browser.close();
