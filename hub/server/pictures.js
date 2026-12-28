// The picture of a unit or building on the cards of the game (T534), made from its 3D
// model. The recipe is fixed, so the Hub runs Blender itself in a few seconds, without a
// Claude chat, beside the stages of the flow. The owner turns it until it fits.
import { execFile } from 'node:child_process';
import { access, mkdtemp, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { usable } from './art-flow.js';
import { addFile, mediaUrl, readArt } from './art.js';
import { loadPictures, pictureFile, pictureSlot, picturesFolder, publishPicture } from './card-picture.js';
import { loadCatalog } from './catalog.js';

const execute = promisify(execFile);
const loadSharp = async () => (await import('sharp')).default;
const fail = (status, message) => Object.assign(new Error(message), { status });
const [stage, slot] = pictureSlot.split('/');
const exists = file => access(file).then(() => true, () => false);
const isBuilding = art => art.kind === 'building';
const modelFile = version => version.files.find(file => /\.glb$/.test(file.name));

// The newest version of a slot that has a model.
const newest = (art, key) => usable(art.slots[key]).findLast(modelFile);
function clipsOf(art) {
  if (isBuilding(art)) return [];
  const clips = Object.keys(art.slots).filter(key => key.startsWith('animation/') && newest(art, key)).map(key => key.slice('animation/'.length));
  return clips.sort((a, b) => (b === 'idle') - (a === 'idle') || a.localeCompare(b));
}

const between = (value, low, high) => typeof value === 'number' && value >= low && value <= high;

// What the game calls each WBC2 code: AAFB is the firebat. A building keeps its name at every level.
async function namesOf(content) {
  const read = async (folder, each) => {
    const files = await readdir(join(content, 'balance', folder)).catch(error => { if (error.code === 'ENOENT') return []; throw error; });
    return (await Promise.all(files.filter(file => file.endsWith('.json')).map(async file => each(JSON.parse(await readFile(join(content, 'balance', folder, file), 'utf8')))))).flat();
  };
  return {
    units: await read('units', ({ id, reference }) => ({ id, code: reference })),
    buildings: await read('buildings', ({ buildings = [] }) => buildings.map(({ id, code }) => ({ id, code }))),
  };
}

export function createPictures({ content, media, reference, blender, script, designs = async () => undefined }) {
  // What every question needs, read once for a list of units.
  async function load() {
    const [{ races }, list, names] = await Promise.all([designs().then(found => loadCatalog(reference, found)), loadPictures(content), namesOf(content)]);
    return { races, list, names };
  }

  // Which card of the game it is, by its name in content/balance.
  function cardOf(art, { races, list, names }) {
    const where = art.race + '/' + art.unit;
    const race = races.find(entry => entry.id === art.race);
    const records = (isBuilding(art) ? race?.buildings : race?.units) ?? [];
    const record = records.find(entry => entry.id === art.unitId || String(entry.code).toLowerCase() === art.unitId) ?? records.find(entry => entry.id === art.unit);
    const known = Object.entries(list.pictures).find(([, recipe]) => recipe.art === where);
    const own = names[isBuilding(art) ? 'buildings' : 'units'];
    const id = known?.[0] ?? (own.find(({ code }) => code && code.toLowerCase() === art.unitId) ?? own.find(entry => entry.id === art.unit))?.id;
    // No card in the game, or the same building in another style: the match shows one of them.
    if (!id || (!known && list.pictures[id])) return null;
    return { id, recipe: known?.[1], icon: record?.icon };
  }

  // null when it has no card, or the game shows another art for it, else { state: todo | review | retake | done, ... }.
  // `view` is the pose and side of the newest one, `shown` the picture in the game now.
  async function stateOf(art, loaded) {
    const now = loaded ?? await load();
    const card = cardOf(art, now);
    if (!card) return null;
    const made = art.slots[pictureSlot];
    const latest = usable(made).at(-1);
    const clips = clipsOf(art);
    const { art: _, id: __, painted: ___, ...last } = latest?.tool?.picture ?? card.recipe ?? {};
    const shown = await exists(join(picturesFolder(content), card.id + '.png'));
    const wait = isBuilding(art) ? (newest(art, 'model/light') ? null : 'It needs its light model first.')
      : clips.length ? null : 'It needs an animation first, for its pose.';
    return {
      id: card.id, wait, clips,
      state: made?.status === 'retake' ? 'retake' : latest ? (made.approved === latest.id ? 'done' : 'review') : shown ? 'done' : 'todo',
      view: isBuilding(art) ? { turn: 285, up: 32, ...last } : { clip: clips[0] ?? 'idle', at: 0, turn: 285, up: 10, ...last },
      version: latest?.id ?? null,
      image: latest?.files.some(file => file.name === pictureFile) ? mediaUrl(art, stage, slot, latest.id, pictureFile) : null,
      original: card.icon ? '/reference-assets/' + card.icon : null,
      shown: shown ? '/ui-pictures/' + card.id + '.png' : null,
    };
  }

  function checkView(view, now) {
    const { clip, at = 0, turn, up } = { ...now.view, ...view };
    if (!between(turn, 0, 360) || !between(up, 0, 90) || !between(at, 0, 1)) throw fail(400, 'Unknown side or height.');
    if (!now.clips.length) return { turn, up };
    if (!now.clips.includes(clip)) throw fail(400, 'Unknown pose.');
    return { clip, at, turn, up };
  }

  let queue = Promise.resolve();
  const make = ({ race, unit, view = {} }) => {
    const run = queue.then(async () => {
      const art = await readArt(content, { race, unit });
      if (!art) throw fail(404, 'No art for this unit.');
      const loaded = await load();
      const now = await stateOf(art, loaded);
      if (!now) throw fail(409, art.name + ' has no card in the game, or another style is on it.');
      if (now.wait) throw fail(409, now.wait);
      const wanted = checkView(view ?? {}, now);
      const key = wanted.clip ? 'animation/' + wanted.clip : 'model/light';
      const version = newest(art, key);
      const source = join(media, 'art', race, unit, key, version.id, modelFile(version).name);
      if (!await exists(source)) throw fail(409, 'The model ' + key + ' ' + version.id + ' is not on this PC.');
      const folder = await mkdtemp(join(tmpdir(), 'warlords-picture-'));
      try {
        const job = join(folder, 'job.json');
        const out = join(folder, pictureFile);
        await writeFile(job, JSON.stringify({ ...wanted, source, size: loaded.list.size, out }));
        try {
          await execute(blender, ['-b', '--factory-startup', '-P', script, '--', '--job', job], { timeout: 120_000, maxBuffer: 16 * 1024 * 1024 });
          await access(out);
        } catch (error) {
          console.error('Picture:', String(error.stderr || error.message).slice(-600));
          throw fail(503, 'Blender did not make the picture. See "The picture on the cards" in art/pipeline/README.md.');
        }
        const added = await addFile({ content, media }, { race, unit, stage, slot, name: pictureFile, data: await readFile(out), author: 'hub', title: 'Picture on the cards',
          note: 'From ' + key + ' ' + version.id, tool: { provider: 'Blender', picture: { id: now.id, art: race + '/' + unit, ...wanted } } });
        return { name: art.name, version: added.slots[pictureSlot].versions.at(-1).id };
      } finally {
        await rm(folder, { recursive: true, force: true });
      }
    });
    queue = run.catch(() => {});
    return run;
  };

  // A drawing somebody painted (T587) goes straight into the game; the owner asks for another one in the Hub.
  async function paint({ race, unit, drawing, author = 'agent', note = '', tool = {} }) {
    const art = await readArt(content, { race, unit });
    if (!art) throw fail(404, 'No art for this unit.');
    const { list, ...names } = await load();
    const card = cardOf(art, { list, ...names });
    if (!card) throw fail(409, art.name + ' has no card in the game, or another style is on it.');
    const { size } = list;
    const sharp = await loadSharp();
    const { width, height } = await sharp(drawing).metadata().catch(() => { throw fail(400, 'This is not a picture.'); });
    if (Math.min(width, height) < size || Math.abs(width - height) > 0.05 * width) throw fail(400, 'The drawing must be a square of at least ' + size + ' px.');
    const small = await sharp(drawing).removeAlpha().resize(size, size, { fit: 'cover' }).png().toBuffer();
    const large = await sharp(drawing).removeAlpha().resize(1024, 1024, { fit: 'cover', withoutEnlargement: true }).webp({ quality: 90 }).toBuffer();
    const target = { race, unit, stage, slot, author };
    const added = await addFile({ content, media }, { ...target, name: pictureFile, data: [small], title: 'Picture on the cards', note,
      tool: { ...tool, picture: { ...card.recipe, id: card.id, art: race + '/' + unit, painted: true } } });
    const version = added.slots[pictureSlot].versions.at(-1).id;
    const { slots } = await addFile({ content, media }, { ...target, name: 'drawing.webp', data: [large], version });
    await publishPicture(content, join(content, 'art', race, unit), slots[pictureSlot].versions.at(-1));
    return { id: card.id, name: art.name, version };
  }

  return { load, stateOf, make, paint };
}
