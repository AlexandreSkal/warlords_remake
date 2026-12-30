import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
import { addFile, approveVersion, artRoute, createArt } from '../server/art.js';
import { loadRaceStyle, validateRaceStyle } from '../server/race-style.js';

const png = Buffer.from('89504e470d0a1a0a', 'hex');
const style = JSON.parse(await readFile(new URL('../../content/art/dwarves/style.json', import.meta.url), 'utf8'));

async function setup(t, source = JSON.stringify(style)) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-style-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const content = join(directory, 'content');
  await mkdir(join(content, 'art/dwarves'), { recursive: true });
  if (source) await writeFile(join(content, 'art/dwarves/style.json'), source);
  const unit = async (id, name, approved) => {
    const target = { race: 'dwarves', unit: id, stage: 'concept', slot: 'character' };
    await createArt(content, { ...target, name });
    for (const file of ['character-front.png', 'in-game.png']) {
      await addFile({ content, media: join(directory, 'media') }, { ...target, name: file, data: png,
        ...(file === 'in-game.png' ? { version: 'v001' } : {}) });
    }
    if (approved) await approveVersion(content, { ...target, version: 'v001' });
  };
  return { content, unit };
}

test('the committed Dwarf style is valid', () => assert.deepEqual(validateRaceStyle(style, 'dwarves'), []));

test('the style of the bases in the game is one of the race (T419)', () => {
  assert.deepEqual(validateRaceStyle({ ...style, gameStyle: 'granite-iron' }, 'dwarves'), []);
  assert.match(validateRaceStyle({ ...style, gameStyle: 'marble' }, 'dwarves').join(), /gameStyle/);
});

test('only units with an approved concept are references', async t => {
  const { content, unit } = await setup(t);
  await unit('dwarf-infantry', 'Dwarf Infantry', true);
  await unit('dwarf-runner', 'Dwarf Runner', false);
  const result = await loadRaceStyle(content, 'dwarves');
  assert.equal(result.style.name, 'Dwarves');
  for (const image of result.references[0].images) {
    assert.match(image.hash, /^[0-9a-f]{64}$/);
    delete image.hash;
  }
  assert.deepEqual(result.references, [{ unit: 'dwarf-infantry', name: 'Dwarf Infantry', version: 'v001', images: [
    { name: 'character-front.png', url: '/art-media/dwarves/dwarf-infantry/concept/character/v001/character-front.png',
      path: 'art/dwarves/dwarf-infantry/concept/character/v001/character-front.png' },
    { name: 'in-game.png', url: '/art-media/dwarves/dwarf-infantry/concept/character/v001/in-game.png',
      path: 'art/dwarves/dwarf-infantry/concept/character/v001/in-game.png' }] }]);
});

test('a race without a style gives null and a broken one says why', async t => {
  const { content } = await setup(t, null);
  assert.equal(await loadRaceStyle(content, 'dwarves'), null);
  const broken = await setup(t, JSON.stringify({ ...style, palette: [{ name: 'Blue', hex: 'blue', use: 'x' }] }));
  await assert.rejects(loadRaceStyle(broken.content, 'dwarves'), /palette/);
  assert.match(validateRaceStyle({ ...style, race: 'undead' }, 'dwarves').join(), /race/);
  assert.match(validateRaceStyle({ ...style, body: null }, 'dwarves').join(), /body/);
});

test('the route answers with the style, 404 without one, 400 for a bad id', async t => {
  const { content } = await setup(t);
  const get = async race => {
    let answer;
    await artRoute({ method: 'GET' }, {}, '/api/art-style/' + race, new URLSearchParams(),
      { content, json: (_, status, data) => { answer = { status, data }; } });
    return answer;
  };
  assert.equal((await get('dwarves')).data.style.race, 'dwarves');
  assert.equal((await get('undead')).status, 404);
  assert.equal((await get('..')).status, 400);
});

test('the CLI prints the style and the reference files', async t => {
  const { content, unit } = await setup(t);
  await unit('dwarf-infantry', 'Dwarf Infantry', true);
  const cli = fileURLToPath(new URL('../server/art-cli.js', import.meta.url));
  const { stdout } = await promisify(execFile)(process.execPath, [cli, 'style', 'dwarves'],
    { env: { ...process.env, HUB_CONTENT_DIR: content } });
  assert.match(stdout, /Those of the Dwarf Hero in the game/);
  assert.match(stdout, /#2F5FA8/);
  assert.ok(stdout.includes(join(content, 'art/dwarves/dwarf-infantry/concept/character/v001/character-front.png')));
});

test('the panel backgrounds of a race are no unit to follow (T551)', async t => {
  const { content, unit } = await setup(t);
  await unit('dwarf-infantry', 'Dwarf Infantry', true);
  const panels = { race: 'dwarves', unit: 'hud-panels', stage: 'concept', slot: 'character' };
  await createArt(content, { ...panels, name: 'Panel backgrounds', kind: 'screen' });
  await addFile({ content, media: join(content, '../media') }, { ...panels, name: 'hero.png', data: png });
  await approveVersion(content, { ...panels, version: 'v001' });
  assert.deepEqual((await loadRaceStyle(content, 'dwarves')).references.map(entry => entry.unit), ['dwarf-infantry']);
});

test('the face guide and its sources are checked (T601)', () => {
  assert.deepEqual(validateRaceStyle({ ...style, face: undefined, sources: undefined }, 'dwarves'), []);
  assert.match(validateRaceStyle({ ...style, face: [{ name: 'Nose' }] }, 'dwarves').join(), /face/);
  assert.match(validateRaceStyle({ ...style, sources: [{ name: 'A film', take: 'The nose' }] }, 'dwarves').join(), /sources/);
  assert.match(validateRaceStyle({ ...style, sources: [{ name: 'A film', take: 'The nose', url: 'javascript:alert(1)' }] }, 'dwarves').join(), /sources/);
});

test('the CLI prints the face guide, or says that the race has none (T601)', async t => {
  const cli = fileURLToPath(new URL('../server/art-cli.js', import.meta.url));
  const print = async source => {
    const { content } = await setup(t, JSON.stringify(source));
    return (await promisify(execFile)(process.execPath, [cli, 'style', 'dwarves'], { env: { ...process.env, HUB_CONTENT_DIR: content } })).stdout;
  };
  const full = await print(style);
  assert.match(full, /Face\n- Test: /);
  assert.match(full, /HeroPic\{0,14/);
  assert.doesNotMatch(full, /NO FACE GUIDE/);
  assert.match(await print({ ...style, face: undefined }), /NO FACE GUIDE/);
});
