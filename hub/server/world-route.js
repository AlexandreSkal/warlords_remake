import { readdir, readFile, realpath } from 'node:fs/promises';
import { join } from 'node:path';
import { campaignPath } from './schema/campaign.js';

const assetTypes = {
  'preview.png': 'image/png',
  'map.jpg': 'image/jpeg',
  'regions.png': 'image/png',
  'borders.json': 'application/json',
  'thumbnail.png': 'image/png',
  'model.glb': 'model/gltf-binary',
};

async function readLocal(root, path) {
  const file = join(root, path);
  try {
    if (await realpath(file) === file) return await readFile(file);
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  return null;
}

async function neutralRecords(root, kind) {
  const directory = 'neutral/' + kind;
  const folder = join(root, directory);
  const entries = await readdir(folder, { withFileTypes: true }).catch(error => {
    if (error.code === 'ENOENT') return [];
    throw error;
  });
  const records = await Promise.all(entries
    .filter(entry => entry.isDirectory() && /^[a-z0-9-]+$/.test(entry.name))
    .sort((a, b) => a.name.localeCompare(b.name))
    .map(async ({ name: id }) => {
      const path = directory + '/' + id + '/' + id + '.json';
      const bytes = await readLocal(root, path);
      if (!bytes) return null;
      let record;
      try {
        record = JSON.parse(bytes.toString('utf8').replace(/^\uFEFF/, ''));
      } catch (error) {
        console.warn(path + ': invalid JSON (' + error.message + ')');
        return null;
      }
      if (record?.id !== undefined && record.id !== id) {
        console.warn(path + ': record id ' + JSON.stringify(record.id) + ' differs from folder id ' + id);
      }
      return { ...record, id, path };
    }));
  return records.filter(Boolean);
}

// The provinces of the campaign map (T628), or null when there are none yet.
export async function loadProvinces(content) {
  const bytes = await readLocal(await realpath(content), campaignPath);
  return bytes && JSON.parse(bytes.toString('utf8').replace(/^\uFEFF/, ''));
}

export async function worldRoute(response, pathname, content, json) {
  const root = await realpath(content);
  if (pathname === '/api/world/neutrals') {
    const [units, objects] = await Promise.all(['units', 'objects'].map(kind => neutralRecords(root, kind)));
    return json(response, 200, { units, objects });
  }
  if (pathname === '/api/world/provinces') {
    const campaign = await loadProvinces(content);
    return campaign ? json(response, 200, campaign) : json(response, 404, { error: 'No provinces yet.' });
  }
  const path = pathname.slice(pathname.indexOf('/', 1) + 1);
  if (!/^(?:world\/maps\/[a-z0-9-]+\/preview\.png|world\/etheria\/(?:map\.jpg|regions\.png|borders\.json|war\/(?:map\.jpg|sword\.webp|(?:castle|banner)-[a-z-]+\.webp))|neutral\/(?:units|objects)\/[a-z0-9-]+\/(?:model\.glb|thumbnail\.png))$/.test(path)) {
    return json(response, 404, { error: 'World asset not found' });
  }
  const bytes = await readLocal(root, path);
  if (!bytes) return json(response, 404, { error: 'World asset not found' });
  response.writeHead(200, { 'Content-Type': path.endsWith('.webp') ? 'image/webp' : assetTypes[path.split('/').at(-1)], 'X-Content-Type-Options': 'nosniff' });
  return response.end(bytes);
}
