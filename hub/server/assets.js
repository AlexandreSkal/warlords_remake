import { constants } from 'node:fs';
import { lstat, open, opendir, realpath } from 'node:fs/promises';
import { extname, join } from 'node:path';

const assetTypes = new Set((
  'glb gltf bin blend fbx obj stl dae 3ds usd usda usdc usdz ' +
  'png jpg jpeg webp gif bmp tga ico avif tif tiff dds ktx ktx2 hdr exr ' +
  'wav mp3 ogg opus flac aac m4a mid midi mp4 webm mov ' +
  'ttf otf woff woff2 zip 7z gz pdf psd kra xcf'
).split(' '));

const ownerLayouts = [
  [/^(races\/[a-z0-9-]+\/units\/[a-z0-9-]+)\//, 'unit.json', path => '/' + path],
  [/^(races\/[a-z0-9-]+\/buildings\/[a-z0-9-]+)\//, 'building.json', path => '/' + path],
  [/^(races\/[a-z0-9-]+)\/hero\./, 'hero.json', path => '/' + path + '/hero'],
  [/^(races\/[a-z0-9-]+)\//, 'race.json', path => '/' + path],
  [/^(buildings\/shared\/[a-z0-9-]+)\//, 'building.json'],
  [/^(heroes\/(?:classes|items)\/[a-z0-9-]+)\//, path => path.split('/')[1] === 'classes' ? 'class.json' : 'item.json', path => '/' + path],
  [/^(magic\/[a-z0-9-]+\/spells\/[a-z0-9-]+)\//, 'spell.json', path => '/' + path],
  [/^(magic\/[a-z0-9-]+)\//, 'school.json', path => '/' + path],
  [/^(world\/maps\/[a-z0-9-]+)\//, 'map.json', path => '/' + path],
  [/^(world)\//, 'world.json', path => '/' + path],
  [/^(neutral\/(?:units|objects)\/[a-z0-9-]+)\//, path => path.split('/').at(-1) + '.json', path => '/world/' + path],
];

const maxModelMetadata = 1024 * 1024;
const maxDepth = 8;
const maxFiles = 2000;
const cacheMs = 10_000;
const cache = new Map();
const inaccessible = error => ['EACCES', 'EPERM'].includes(error.code);
const skippable = error => inaccessible(error) || ['ENOENT', 'ENOTDIR', 'ELOOP'].includes(error.code);

async function readModelMetadata(file, type, size) {
  let offset = 0;
  let length = size;
  if (type === 'glb') {
    const header = Buffer.alloc(20);
    const { bytesRead } = await file.read(header, 0, header.length, 0);
    if (bytesRead !== header.length || header.toString('ascii', 0, 4) !== 'glTF' ||
        header.readUInt32LE(4) !== 2 || header.readUInt32LE(8) !== size ||
        header.toString('ascii', 16, 20) !== 'JSON') throw new Error('Invalid GLB header');
    offset = header.length;
    length = header.readUInt32LE(12);
  }
  if (offset + length > size) throw new Error('Incomplete model metadata');
  if (length > maxModelMetadata) return { triangles: null, clips: [], validation: 'metadata too large' };
  const metadata = Buffer.alloc(length);
  const { bytesRead } = await file.read(metadata, 0, length, offset);
  if (bytesRead !== length) throw new Error('Incomplete model metadata');
  const model = JSON.parse(metadata.toString('utf8').replace(/^\uFEFF/, ''));
  if (model?.asset?.version !== '2.0') throw new Error('Expected glTF 2.0');
  let triangles = 0;
  for (const mesh of model.meshes ?? []) {
    for (const primitive of mesh.primitives) {
      const mode = primitive.mode ?? 4;
      if (![4, 5, 6].includes(mode)) continue;
      const count = model.accessors?.[primitive.indices ?? primitive.attributes?.POSITION]?.count;
      if (!Number.isSafeInteger(count) || count < 0 || (mode === 4 && count % 3 !== 0)) {
        throw new Error('Invalid triangle accessor');
      }
      triangles += mode === 4 ? count / 3 : Math.max(0, count - 2);
    }
  }
  const clips = (model.animations ?? []).map((clip, i) =>
    typeof clip.name === 'string' && clip.name ? clip.name : 'Animation ' + (i + 1));
  return { triangles, clips, validation: 'valid' };
}

async function inspect(root, path, type) {
  const absolute = join(root, path);
  if (await realpath(absolute) !== absolute) return null;
  const entry = await lstat(absolute);
  if (!entry.isFile()) return null;
  const { size } = entry;
  const defaults = { triangles: null, clips: [], validation: size ? 'present' : 'invalid' };
  if (type !== 'glb' && type !== 'gltf') return { path, type, size, ...defaults };
  const file = await open(absolute, constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0));
  try {
    const stat = await file.stat();
    if (!stat.isFile() || stat.dev !== entry.dev || stat.ino !== entry.ino) return null;
    let metadata;
    try {
      metadata = await readModelMetadata(file, type, stat.size);
    } catch (error) {
      if (inaccessible(error)) return null;
      metadata = { ...defaults, validation: 'invalid' };
    }
    return { path, type, size, ...metadata };
  } finally {
    await file.close();
  }
}

async function scanContentTree(root) {
  const files = new Set();
  let truncated = false;
  async function walk(parts) {
    try {
      const directory = await opendir(join(root, ...parts));
      for await (const entry of directory) {
        if (entry.name.startsWith('.')) continue;
        const next = [...parts, entry.name];
        if (entry.isDirectory()) {
          if (parts.length === maxDepth) truncated = true;
          else if (await walk(next)) return true;
        } else if (entry.isFile()) {
          if (files.size === maxFiles) {
            truncated = true;
            return true;
          }
          files.add(next.join('/'));
        }
      }
    } catch (error) {
      if (!skippable(error)) throw error;
    }
    return false;
  }
  await walk([]);
  const assets = [];
  for (const path of [...files].sort()) {
    const type = extname(path).slice(1).toLowerCase();
    if (!assetTypes.has(type)) continue;
    const asset = await inspect(root, path, type).catch(error => {
      if (skippable(error)) return null;
      throw error;
    });
    if (!asset) continue;
    const layout = ownerLayouts.find(([pattern]) => pattern.test(path));
    const directory = layout?.[0].exec(path)[1];
    const descriptor = directory && directory + '/' + (typeof layout[1] === 'function' ? layout[1](directory) : layout[1]);
    asset.owner = files.has(descriptor) ? { path: descriptor, url: layout[2]?.(directory) ?? null } : null;
    assets.push(asset);
  }
  return { assets, truncated };
}

export async function scanAssets(root, race) {
  try {
    root = await realpath(root);
  } catch (error) {
    if (skippable(error)) return { assets: [], truncated: false };
    throw error;
  }
  const now = Date.now();
  for (const [tree, entry] of cache) {
    if (entry.expires <= now) cache.delete(tree);
  }
  let cached = cache.get(root);
  if (!cached) {
    cached = { expires: Infinity };
    cached.result = scanContentTree(root).then(result => {
      cached.expires = Date.now() + cacheMs;
      return result;
    }, error => {
      cache.delete(root);
      throw error;
    });
    cache.set(root, cached);
  }
  const result = await cached.result;
  if (race === null || race === undefined) return result;
  return {
    ...result,
    assets: result.assets.filter(asset => asset.path.startsWith('races/' + race + '/')),
  };
}
