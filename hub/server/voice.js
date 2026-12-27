// The voice of a unit (T267): its WBC2 lines with the timbre the owner chose
// (content/voice/recipe.json). A fixed recipe, so the Hub runs it itself in a few
// seconds, without a Claude chat, beside the other stages of the flow.
import { execFile } from 'node:child_process';
import { createReadStream } from 'node:fs';
import { access, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';
import { promisify } from 'node:util';
import { addFile, readArt } from './art.js';
import { loadCatalog } from './catalog.js';
import { loadReferenceSounds } from './files.js';

const execute = promisify(execFile);
const fail = (status, message) => Object.assign(new Error(message), { status });
const place = { stage: 'voice', slot: 'lines' };
export const voiceSlot = place.stage + '/' + place.slot;

// ADGXCantBuild.wav -> cant-build, ADGXSelect2.wav -> select-2
export const lineName = file => file.replace(/\.[^.]+$/, '').slice(4)
  .replace(/([a-z])([A-Z0-9])/g, '$1-$2').toLowerCase();

const plain = text => String(text ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');

export function createVoices({ content, media, reference, python, script, designs = async () => undefined }) {
  async function readVoice(file) {
    try {
      return JSON.parse(await readFile(join(content, 'voice', file), 'utf8'));
    } catch (error) {
      if (error.code === 'ENOENT') return null;
      throw error;
    }
  }

  // What every question needs, read once for a list of units.
  async function load() {
    const [{ races }, sounds, recipe] = await Promise.all([
      designs().then(found => loadCatalog(reference, found)), loadReferenceSounds(reference), readVoice('recipe.json')]);
    return { races, sounds, recipe };
  }

  // The same record the art page finds (catalogUnit in public/art-compare.js).
  function linesOf(art, { races, sounds }) {
    if (art.kind === 'building') return [];
    const records = races.find(entry => entry.id === art.race)?.units ?? [];
    const record = records.find(entry => entry.id === art.unitId) ?? records.find(entry => entry.id === art.unit)
      ?? records.find(entry => plain(entry.name) === plain(art.name));
    // The catalog leaves out what is not trained, as a hero: his art names his WBC2 code (T556).
    const code = String(record?.code ?? record?.id ?? art.unitId ?? '').toUpperCase();
    const seen = new Set();
    return Object.values((code && sounds.units[code]) ?? {}).flat()
      .map(file => ({ name: lineName(file), from: join(reference, 'sounds/speech', file) }))
      .filter(({ name }) => name && !seen.has(name) && seen.add(name));
  }

  // null when WBC2 has no line for it, else { lines, state }: todo, review, retake or done.
  async function stateOf(art, loaded) {
    const now = loaded ?? await load();
    const lines = linesOf(art, now).length;
    if (!lines || !now.recipe) return null;
    const slot = art.slots[voiceSlot];
    const latest = slot?.versions.at(-1);
    // A version somebody made by hand has no recipe and is never out of date.
    const old = latest?.tool?.recipe && latest.tool.recipe !== now.recipe.id;
    const state = !latest || old ? 'todo' : slot.requests.some(entry => !entry.closedBy) ? 'retake'
      : slot.approved === latest.id ? 'done' : 'review';
    return { lines, state };
  }

  // What the WBC2 lines of a unit say, by line name (T286). A line nobody wrote down is left out.
  async function textsOf(art) {
    const [loaded, texts] = await Promise.all([load(), readVoice('wbc2-lines.json')]);
    return Object.fromEntries(linesOf(art, loaded).map(({ name, from }) => [name, texts?.[basename(from)]]).filter(([, text]) => text));
  }

  let queue = Promise.resolve();
  const make = ({ race, unit }) => {
    const run = queue.then(async () => {
      const art = await readArt(content, { race, unit });
      if (!art) throw fail(404, 'No art for this unit.');
      const loaded = await load();
      const now = await stateOf(art, loaded);
      if (!now) throw fail(409, 'WBC2 has no lines for ' + art.name + '.');
      if (now.state !== 'todo') throw fail(409, 'The voice is made already. Ask for a new version on its card.');
      const { id, name, throat, pitch, grit } = loaded.recipe;
      const folder = await mkdtemp(join(tmpdir(), 'warlords-voice-'));
      try {
        const lines = [];
        for (const line of linesOf(art, loaded)) {
          // The list may name a file that was not extracted.
          if (await access(line.from).then(() => true, () => false)) lines.push({ ...line, to: join(folder, line.name + '.wav') });
        }
        if (!lines.length) throw fail(409, 'The WBC2 sounds are not on this PC.');
        const job = join(folder, 'job.json');
        await writeFile(job, JSON.stringify({ recipe: { throat, pitch, grit }, lines }));
        try {
          await execute(python, [script, job], { timeout: 120_000 });
          await Promise.all(lines.map(line => access(line.to)));
        } catch (error) {
          console.error('Voice:', String(error.stderr || error.message).slice(-600));
          throw fail(503, 'The voice tool did not work. See art/pipeline/voice/README.md.');
        }
        let version;
        for (const line of lines) {
          for (const [file, from] of [[line.name + '.wav', line.to], [line.name + '-original.wav', line.from]]) {
            const added = await addFile({ content, media }, { race, unit, ...place, name: file, data: createReadStream(from), author: 'hub', version,
              ...(version ? {} : { title: 'Voice', note: 'Voice ' + id + ', ' + name + ': the WBC2 lines, a little changed (T267)', tool: { provider: 'Praat', recipe: id, throat, pitch, grit } }) });
            version ??= added.slots[voiceSlot].versions.at(-1).id;
          }
        }
        return { name: art.name, lines: lines.length, version };
      } finally {
        await rm(folder, { recursive: true, force: true });
      }
    });
    queue = run.catch(() => {});
    return run;
  };

  return { load, stateOf, textsOf, make };
}
