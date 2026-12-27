import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdir, mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { addFile, artRoute, createArt, findArt, listArt, readArt, updateArt } from '../server/art.js';
import { buildPrompt } from '../server/art-flow.js';
import { styleOrders } from '../server/building-styles.js';
import { loadRaceStyle, validateRaceStyle } from '../server/race-style.js';
import { entriesOf } from '../public/art-compare.js';
import { inStyle, missingIn } from '../public/building-styles.js';

const source = JSON.parse(await readFile(new URL('../../content/art/dwarves/style.json', import.meta.url), 'utf8'));
const styles = [{ id: 'wbc2', name: 'Original (WBC2)', summary: 'Ochre clay.' }, { id: 'granite-iron', name: 'Granite and Iron', summary: 'Cut granite.' }];
const citadel = { race: 'dwarves', unit: 'citadel', name: 'Citadel', unitId: 'bkd0', kind: 'building' };

async function setup(t) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-skins-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const content = join(root, 'content');
  await mkdir(join(content, 'art/dwarves'), { recursive: true });
  await writeFile(join(content, 'art/dwarves/style.json'), JSON.stringify({ ...source, buildingStyles: styles }));
  const get = async path => {
    const url = new URL(path, 'http://hub');
    let answer;
    await artRoute({ method: 'GET' }, {}, url.pathname, url.searchParams, { content, json: (_, status, data) => { answer = { status, data }; } });
    return answer;
  };
  const picture = (unit, slot = 'character') => addFile({ content, media: join(root, 'media') },
    { race: 'dwarves', unit, stage: 'concept', slot, name: 'sheet.png', data: Buffer.from('x') });
  return { root, content, get, picture };
}

test('the Dwarves have the original style and the one of the Citadel, and all their buildings say theirs', async () => {
  const content = fileURLToPath(new URL('../../content', import.meta.url));
  assert.deepEqual(source.buildingStyles.map(style => style.id), ['wbc2', 'granite-iron']);
  const styleOf = async unit => (await readArt(content, { race: 'dwarves', unit })).style;
  assert.deepEqual(await Promise.all(['tower-dwarf', 'armory', 'citadel'].map(styleOf)), ['wbc2', 'wbc2', 'granite-iron']);
});

test('building styles need an id, a name and a summary, once each', () => {
  const errors = buildingStyles => validateRaceStyle({ ...source, buildingStyles }, 'dwarves').join();
  assert.equal(errors(undefined), '');
  assert.equal(errors(styles), '');
  for (const wrong of [{}, [{ id: 'x', name: 'X' }], [{ ...styles[0], id: 'Not an id' }], [styles[0], styles[0]]]) assert.match(errors(wrong), /buildingStyles/);
});

test('the same building has one art for each style', async t => {
  const { content } = await setup(t);
  assert.equal((await createArt(content, { ...citadel, style: 'granite-iron' })).unit, 'citadel');
  const clay = await createArt(content, citadel);
  assert.deepEqual([clay.unit, clay.style, clay.name], ['citadel-wbc2', 'wbc2', 'Citadel'], 'the first style when none is said');
  for (const style of ['wbc2', 'granite-iron']) await assert.rejects(createArt(content, { ...citadel, style }), { status: 409 });
  await assert.rejects(createArt(content, { ...citadel, style: 'marble' }), /Unknown style.*wbc2, granite-iron/);
  await assert.rejects(updateArt(content, { race: 'dwarves', unit: 'citadel', style: 'wbc2' }), { status: 409 });
  await assert.rejects(createArt(content, { race: 'dwarves', unit: 'citadel', name: 'Another thing', kind: 'building', style: 'wbc2' }), { status: 409 });
  const unit = await createArt(content, { race: 'dwarves', unit: 'runner', name: 'Runner' });
  assert.equal(unit.style, undefined);
  await assert.rejects(createArt(content, { race: 'dwarves', unit: 'smith', name: 'Smith', style: 'wbc2' }), { status: 400 });
  await assert.rejects(createArt(content, { race: 'elves', unit: 'hall', name: 'Hall', kind: 'building', style: 'wbc2' }), { status: 400 });
  assert.equal((await createArt(content, { race: 'elves', unit: 'hall', name: 'Hall', kind: 'building' })).style, undefined);
});

test('a building is found in the style asked for, and the route tells which ones exist', async t => {
  const { content, get } = await setup(t);
  await createArt(content, { ...citadel, style: 'granite-iron' });
  const find = async style => (await findArt(content, { race: 'dwarves', unit: 'bkd0', name: 'Citadel 1', style }))?.unit ?? null;
  assert.deepEqual([await find(), await find('granite-iron'), await find('wbc2')], ['citadel', 'citadel', null]);
  assert.equal((await get('/api/art/dwarves/bkd0?style=wbc2')).status, 404);
  assert.deepEqual((await get('/api/art-styles/dwarves/bkd0')).data, { style: 'granite-iron',
    styles: [{ ...styles[0], art: null }, { ...styles[1], art: 'citadel' }] });
  await createArt(content, { ...citadel, style: 'wbc2' });
  assert.equal(await find('wbc2'), 'citadel-wbc2');
  const clay = (await get('/api/art-styles/dwarves/citadel-wbc2')).data;
  assert.deepEqual([clay.style, clay.styles.map(style => style.art)], ['wbc2', ['citadel-wbc2', 'citadel']]);
  assert.deepEqual((await get('/api/art-styles/dwarves/baar?name=Armory')).data, { style: null, styles: styles.map(style => ({ ...style, art: null })) });
  assert.deepEqual((await get('/api/art-styles/elves/hall')).data, { style: null, styles: [] });
  assert.deepEqual((await get('/api/art-styles')).data, { dwarves: styles });
  assert.equal((await get('/api/art-styles/Dwarves/x')).status, 400);
});

test('the list names the style, and choosing one leaves the others out', async t => {
  const { content } = await setup(t);
  await createArt(content, { ...citadel, style: 'granite-iron' });
  await createArt(content, { race: 'dwarves', unit: 'armory', name: 'Armory', unitId: 'baar', kind: 'building' });
  await createArt(content, { race: 'dwarves', unit: 'runner', name: 'Runner' });
  const arts = await listArt(content);
  assert.deepEqual(arts.map(entry => [entry.unit, entry.style, entry.styleName]),
    [['armory', 'wbc2', 'Original (WBC2)'], ['citadel', 'granite-iron', 'Granite and Iron'], ['runner', null, null]]);
  const all = { dwarves: styles };
  assert.deepEqual(inStyle(arts, all, 'wbc2').map(entry => entry.unit), ['armory', 'runner']);
  assert.deepEqual(missingIn(arts, all, 'wbc2').map(entry => entry.unit), ['citadel']);
  assert.deepEqual(inStyle(arts, all, '').length, 3);
  assert.deepEqual(missingIn(arts, all, ''), []);
  // A race without that style shows what it has.
  assert.deepEqual(inStyle(arts, { dwarves: [styles[1]] }, 'wbc2').length, 3);
});

test('Art compare offers every style of a building', () => {
  const catalog = { races: [{ id: 'dwarves', name: 'Dwarves', units: [], buildings: [{ id: 'bkd0', name: 'Citadel 1' }, { id: 'baar', name: 'Armory' }] }] };
  const art = (unit, unitId, styleName) => ({ race: 'dwarves', unit, name: 'Citadel', unitId, kind: 'building', styleName });
  const arts = [art('citadel', 'bkd0', 'Granite and Iron'), art('citadel-wbc2', 'bkd0', 'Original (WBC2)'), { ...art('armory', 'baar', 'Original (WBC2)'), name: 'Armory' }];
  assert.deepEqual(entriesOf(catalog, arts, 'dwarves', 'buildings').map(entry => [entry.id, entry.name]),
    [['citadel', 'Citadel 1 · Granite and Iron'], ['citadel-wbc2', 'Citadel 1 · Original (WBC2)'], ['armory', 'Armory']]);
});

test('a run is told the style, the buildings to follow and the ones not to', async t => {
  const { content, picture } = await setup(t);
  await createArt(content, { ...citadel, style: 'granite-iron' });
  await createArt(content, { race: 'dwarves', unit: 'armory', name: 'Armory', unitId: 'baar', kind: 'building' });
  await createArt(content, { race: 'dwarves', unit: 'temple', name: 'Temple', kind: 'building' });
  await picture('armory');
  const clay = await createArt(content, citadel);
  const orders = buildPrompt(clay, { stage: 'options', style: await styleOrders(content, clay) });
  assert.match(orders, /^Citadel, Original \(WBC2\) \(dwarves\)/);
  assert.match(orders, /Ochre clay\./);
  assert.match(orders, /`dwarves\/armory`/);
  assert.doesNotMatch(orders, /dwarves\/temple/, 'nothing to look at yet');
  assert.match(orders, /`dwarves\/citadel` \(Granite and Iron\)/);
  assert.match(orders, /all three options/);
  assert.match(orders, /never over it/, 'the style in the game is not replaced');
  assert.equal(await styleOrders(content, { race: 'elves', unit: 'hall', kind: 'building' }), null);
});

test('the CLI keeps to the media folder beside its content, so a test never moves the real one (T544)', async t => {
  const { root } = await setup(t);
  const content = join(root, 'checkout/content');
  await mkdir(content, { recursive: true });
  const env = { ...process.env, HUB_CONTENT_DIR: content };
  delete env.HUB_ART_MEDIA_DIR;
  const run = (...args) => promisify(execFile)(process.execPath, [fileURLToPath(new URL('../server/art-cli.js', import.meta.url)), ...args], { env });
  await run('create', 'dwarves', 'media-probe', 'Probe');
  await run('delete', 'dwarves', 'media-probe');
  assert.equal((await readdir(join(root, 'warlords-media/.trash'))).length, 1);
});

test('the CLI creates in a style, sets it and prints the styles', async t => {
  const { root, content, picture } = await setup(t);
  const cli = fileURLToPath(new URL('../server/art-cli.js', import.meta.url));
  const run = async (...args) => (await promisify(execFile)(process.execPath, [cli, ...args], { env: { ...process.env, HUB_CONTENT_DIR: content, HUB_ART_MEDIA_DIR: join(root, 'media') } })).stdout;
  await run('create', 'dwarves', 'citadel', 'Citadel', '--kind', 'building', '--style', 'granite-iron');
  assert.match(await run('create', 'dwarves', 'citadel', 'Citadel', '--kind', 'building', '--style', 'wbc2'), /dwarves\/citadel-wbc2/);
  await run('delete', 'dwarves', 'citadel-wbc2');
  assert.match(await run('set', 'dwarves', 'citadel', '--style', 'wbc2'), /Original|wbc2/);
  await picture('citadel');
  await run('approve', 'dwarves', 'citadel', 'concept', 'character', 'v001');
  assert.match(await run('style', 'dwarves'), /granite-iron.*Cut granite[\s\S]*Citadel, Original \(WBC2\) v001/);
  assert.equal((await loadRaceStyle(content, 'dwarves')).references[0].style, 'Original (WBC2)');
});
