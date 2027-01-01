import { expect, test } from './hub-fixture.js';
import { newArt } from './art-helpers.js';

// A triangle that moves one metre to the side in two seconds.
function glb() {
  const numbers = Buffer.from(new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 2, 0, 0, 0, 1, 0, 0]).buffer);
  const json = Buffer.from(JSON.stringify({ asset: { version: '2.0' }, scene: 0, scenes: [{ nodes: [0] }], nodes: [{ mesh: 0 }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0 } }] }], buffers: [{ byteLength: numbers.length }],
    bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: 36 }, { buffer: 0, byteOffset: 36, byteLength: 8 }, { buffer: 0, byteOffset: 44, byteLength: 24 }],
    accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [0, 0, 0], max: [1, 1, 0] },
      { bufferView: 1, componentType: 5126, count: 2, type: 'SCALAR', min: [0], max: [2] }, { bufferView: 2, componentType: 5126, count: 2, type: 'VEC3' }],
    animations: [{ name: 'Walk', samplers: [{ input: 1, output: 2 }], channels: [{ sampler: 0, target: { node: 0, path: 'translation' } }] }] }));
  const text = Buffer.concat([json, Buffer.alloc((4 - json.length % 4) % 4, ' ')]);
  const word = (...values) => { const bytes = Buffer.alloc(values.length * 4); values.forEach((value, at) => bytes.writeUInt32LE(value, at * 4)); return bytes; };
  return Buffer.concat([word(0x46546c67, 2, 28 + text.length + numbers.length, text.length, 0x4e4f534a), text, word(numbers.length, 0x004e4942), numbers]);
}

test('two versions of a movement play side by side, and can be slowed down and stopped', async ({ page }) => {
  await newArt(page, 'mover', 'Mover');
  await page.evaluate(async data => {
    const bytes = Uint8Array.from(atob(data), char => char.charCodeAt(0));
    for (const [slot, name] of [['walk', 'Walk.glb'], ['walk', 'Walk.glb'], ['attack', 'Attack.glb']]) {
      const response = await fetch('/api/art/rangers/mover/animation/' + slot + '/files?name=' + name,
        { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: bytes });
      if (!response.ok) throw new Error(await response.text());
    }
  }, glb().toString('base64'));
  await page.reload();
  await page.getByRole('link', { name: 'Movements, before and after' }).click();
  await page.getByRole('button', { name: 'walk' }).click();
  await expect(page).toHaveURL(/motion\?clip=walk&before=v001&after=v002$/);
  const before = page.getByRole('region', { name: 'Before' });
  const after = page.getByRole('region', { name: 'After' });
  await expect(before.getByRole('combobox')).toHaveValue('v001');
  await expect(after.getByRole('combobox')).toHaveValue('v002');
  for (const side of [before, after]) await expect(side.locator('canvas')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Dust' })).toHaveCount(0); // Only units that the settings of the effects name.
  const moment = page.getByRole('slider', { name: 'Moment of the movement' });
  const start = await moment.inputValue();
  await expect.poll(() => moment.inputValue()).not.toBe(start);
  await page.getByRole('button', { name: 'Quarter' }).click();
  await expect(page.getByRole('button', { name: 'Quarter' })).toHaveAttribute('aria-pressed', 'true');
  await page.getByRole('button', { name: 'Pause' }).click();
  const held = await moment.inputValue();
  await page.waitForTimeout(200);
  expect(await moment.inputValue()).toBe(held);
  await after.getByRole('combobox').selectOption('v001');
  await expect(page).toHaveURL(/after=v001$/);
});

test('a unit that sweeps the ground shows its dust, and it can be switched off', async ({ page }) => {
  await page.route('**/api/effects/settings', route => route.fulfill({ json: { sweeps: { sweeper: 1 } } }));
  await newArt(page, 'sweeper', 'Sweeper');
  await page.evaluate(async data => {
    const bytes = Uint8Array.from(atob(data), char => char.charCodeAt(0));
    const response = await fetch('/api/art/rangers/sweeper/animation/attack/files?name=Attack.glb',
      { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: bytes });
    if (!response.ok) throw new Error(await response.text());
  }, glb().toString('base64'));
  await page.goto('/production/art/rangers/sweeper/motion');
  const dust = page.getByRole('button', { name: 'Dust' });
  await expect(dust).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByRole('region', { name: 'After' }).locator('canvas')).toBeVisible(); // No piece in the hand: no dust, no error.
  await dust.click();
  await expect(dust).toHaveAttribute('aria-pressed', 'false');
});

test('on a phone both versions stay side by side and fit the screen', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/production/art/rangers/scout/motion');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(/movements$/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});
