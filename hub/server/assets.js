import { constants } from 'node:fs';
import { lstat, open, readdir, realpath } from 'node:fs/promises';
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

const maxModelMetadata = 8 * 1024 * 1024;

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
  if (length > maxModelMetadata) return { triangles: null, clips: [], validation: 'metadata too large' };
  if (offset + length > size) throw new Error('Incomplete model metadata');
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
    } catch {
      metadata = { ...defaults, validation: 'invalid' };
    }
    return { path, type, size, ...metadata };
  } finally {
    await file.close();
  }
}

export async function scanAssets(root, race) {
  const files = new Set();
  async function walk(parts) {
    const entries = await readdir(join(root, ...parts), { withFileTypes: true });
    for (const entry of entries) {
      if (entry.name.startsWith('.')) continue;
      const next = [...parts, entry.name];
      if (entry.isDirectory()) await walk(next);
      else if (entry.isFile()) files.add(next.join('/'));
    }
  }
  try {
    root = await realpath(root);
    await walk([]);
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  const assets = [];
  for (const path of [...files].sort()) {
    const type = extname(path).slice(1).toLowerCase();
    if (!assetTypes.has(type) || (race && path.split('/').slice(0, 2).join('/') !== 'races/' + race)) continue;
    const asset = await inspect(root, path, type).catch(error => {
      if (['ENOENT', 'ENOTDIR', 'ELOOP'].includes(error.code)) return null;
      throw error;
    });
    if (!asset) continue;
    const layout = ownerLayouts.find(([pattern]) => pattern.test(path));
    const directory = layout?.[0].exec(path)[1];
    const descriptor = directory && directory + '/' + (typeof layout[1] === 'function' ? layout[1](directory) : layout[1]);
    asset.owner = files.has(descriptor) ? { path: descriptor, url: layout[2]?.(directory) ?? null } : null;
    assets.push(asset);
  }
  return assets;
}
