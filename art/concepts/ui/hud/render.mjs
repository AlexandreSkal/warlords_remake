// Draws every proposal in every state: node render.mjs <round: 1, 2 or 3> <folder>. Playwright comes from hub/node_modules.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium } = createRequire(process.env.HUB ?? new URL('../../../../hub/', import.meta.url))('playwright');
const [round = '2', out = '.'] = process.argv.slice(2);
const [file, proposals, states] = round === '1'
  ? ['mock.html', 'abc', ['hero', 'army', 'citadel', 'build', 'spells']]
  : ['mock-v002.html', round === '3' ? 'e' : 'def', ['hero', 'army', 'citadel', 'armory', 'build', 'spells', 'sheet']];
mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
await Promise.all([...proposals].flatMap(p => states.map(async s => {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto(new URL(`${file}?p=${p}&s=${s}&r=${round}`, import.meta.url).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: `${out}/${round === '3' ? '' : p + '-'}${s}.jpg`, quality: 88, type: 'jpeg' });
  console.log(p, s, (await page.evaluate('covered()')).toFixed(1) + '%', JSON.stringify(await page.evaluate('spill()')));
})));
await browser.close();
