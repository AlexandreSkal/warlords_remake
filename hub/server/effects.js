// The Effects page (T280): content/effects/library.json, its stills beside it and
// the films in the media folder, outside git.
import { readFile, realpath } from 'node:fs/promises';
import { join } from 'node:path';
import { sendFile } from './art.js';

export const effectsPath = 'effects/library.json';
const mediaFile = /^[a-z0-9]+(?:-[a-z0-9]+)*\.(mp4|jpg)$/;

export async function loadEffects(content) {
  return JSON.parse(await readFile(join(content, effectsPath), 'utf8'));
}

export async function effectsRoute(request, response, pathname, searchParams, { json, content, media }) {
  if (!['GET', 'HEAD'].includes(request.method)) return false;
  // The settings are those the game reads, for the pages that show the same effect (T727).
  const path = { '/api/effects': effectsPath, '/api/effects/settings': 'effects/settings.json' }[pathname];
  if (path) {
    try {
      json(response, 200, JSON.parse(await readFile(join(content, path), 'utf8')));
    } catch (error) {
      if (error.code !== 'ENOENT' && !(error instanceof SyntaxError)) throw error;
      json(response, 500, { error: 'Could not read ' + path + '.' });
    }
    return true;
  }
  if (!pathname.startsWith('/effects-media/')) return false;
  const name = pathname.slice('/effects-media/'.length);
  const kind = mediaFile.exec(name)?.[1];
  const file = kind && join(kind === 'mp4' ? join(media, 'effects') : join(content, 'effects/stills'), name);
  // A link that leads elsewhere is not one of our files.
  if (!file || await realpath(file).catch(() => null) !== file) json(response, 404, { error: 'Effect file not found' });
  else await sendFile(request, response, file, name, searchParams);
  return true;
}
