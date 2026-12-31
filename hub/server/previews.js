// Light copies of the art files (T174): WebP pictures, video posters and small
// GLBs. They live in a cache folder that can be deleted at any time; originals
// are never touched. When a copy cannot be made the caller sends the original.
import { execFile } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { mkdir, readdir, rename, rm, stat } from 'node:fs/promises';
import { extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const run = promisify(execFile);
const hub = fileURLToPath(new URL('../', import.meta.url));
const worker = fileURLToPath(new URL('./model-preview.js', import.meta.url));
const recipe = 1; // raise it when the way copies are made changes
export const widths = [480, 960];
const types = { image: 'image/webp', video: 'image/webp', model: 'model/gltf-binary' };
const kinds = { png: 'image', jpg: 'image', jpeg: 'image', webp: 'image', mp4: 'video', webm: 'video', glb: 'model' };
const kindOf = file => kinds[extname(file).slice(1).toLowerCase()];

export const cacheRoot = () => process.env.HUB_CACHE_DIR || join(hub, 'cache');

async function picture(input, output, width) {
  const { default: sharp } = await import('sharp');
  await sharp(input).rotate().resize({ width, withoutEnlargement: true }).webp({ quality: 80 }).toFile(output);
}

async function poster(file, output, width) {
  const { stdout } = await run('ffmpeg', ['-v', 'error', '-i', file, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'],
    { encoding: 'buffer', maxBuffer: 64 * 1024 * 1024, timeout: 30_000 });
  await picture(stdout, output, width);
}

// A 33 MB model takes seconds of CPU, so it runs outside the server, at low priority.
const model = (file, output) => run('nice', ['-n', '10', process.execPath, worker, file, output], { timeout: 180_000 });

// Few at a time: a page asks for many at once.
function lane(limit) {
  let active = 0;
  const waiting = [];
  return async task => {
    if (active >= limit) await new Promise(resolve => waiting.push(resolve));
    else active += 1;
    try {
      return await task();
    } finally {
      const next = waiting.shift();
      if (next) next();
      else active -= 1;
    }
  };
}
const lanes = { image: lane(4), video: lane(2), model: lane(1) };
const pending = new Map();
const failed = new Set();

// { file, type } of the light copy, or null when there is none to give.
export async function preview(file, variant) {
  const kind = kindOf(file);
  const width = Number(variant);
  if (!kind || (kind === 'model' ? variant !== 'light' : !(kind === 'image' && width === 160) && !widths.includes(width))) return null;
  const { size, mtimeMs } = await stat(file);
  const key = createHash('sha1').update([recipe, file, size, mtimeMs, variant].join('\n')).digest('hex');
  if (failed.has(key)) return null;
  const folder = join(cacheRoot(), key.slice(0, 2));
  const output = join(folder, key + (kind === 'model' ? '.glb' : '.webp'));
  const result = { file: output, type: types[kind] };
  if (await stat(output).catch(() => null)) return result;
  if (!pending.has(key)) {
    pending.set(key, lanes[kind](async () => {
      const temporary = join(folder, randomUUID() + (kind === 'model' ? '.glb' : '.webp'));
      try {
        await mkdir(folder, { recursive: true });
        await { image: picture, video: poster, model }[kind](file, temporary, width);
        await rename(temporary, output);
        return true;
      } catch (error) {
        failed.add(key); // Not tried again until the Hub restarts.
        console.error('No light copy of ' + file + ': ' + error.message.split('\n')[0]);
        return false;
      } finally {
        await rm(temporary, { force: true }).catch(() => {});
      }
    }).finally(() => pending.delete(key)));
  }
  return await pending.get(key) ? result : null;
}

// Makes the copies that are missing, one by one, so the first visit is fast too.
export async function warmPreviews(roots) {
  for (const root of roots) {
    const entries = await readdir(join(root, 'art'), { recursive: true, withFileTypes: true }).catch(() => []);
    for (const entry of entries) {
      if (!entry.isFile() || !kindOf(entry.name)) continue;
      const file = join(entry.parentPath, entry.name);
      for (const variant of kindOf(file) === 'model' ? ['light'] : widths) await preview(file, variant).catch(() => null);
    }
  }
}
