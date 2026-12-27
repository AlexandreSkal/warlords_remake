// The Music page (T556): content/music/pieces.json, and the sounds in the media
// folder, outside git: ambient-1.mp3 is ours, ambient-1-wbc2.mp3 that of WBC2.
import { access, readFile, realpath } from 'node:fs/promises';
import { join } from 'node:path';
import { sendFile } from './art.js';

export const musicPath = 'music/pieces.json';
const soundFile = /^[a-z0-9]+(?:-[a-z0-9]+)*\.mp3$/;

export async function loadMusic(content) {
  return JSON.parse(await readFile(join(content, musicPath), 'utf8'));
}

export async function musicRoute(request, response, pathname, searchParams, { json, content, media }) {
  if (!['GET', 'HEAD'].includes(request.method)) return false;
  const folder = join(media, 'sounds/music');
  if (pathname === '/api/music') {
    try {
      const { summary, pieces } = await loadMusic(content);
      const there = name => access(join(folder, name)).then(() => '/music-media/' + name, () => null);
      json(response, 200, { summary, pieces: await Promise.all(Object.entries(pieces).map(async ([id, piece]) =>
        ({ id, name: piece.name, plays: piece.plays, caption: piece.caption, ours: await there(id + '.mp3'), wbc2: await there(id + '-wbc2.mp3') }))) });
    } catch (error) {
      if (error.code !== 'ENOENT' && !(error instanceof SyntaxError)) throw error;
      json(response, 500, { error: 'Could not read ' + musicPath + '.' });
    }
    return true;
  }
  if (!pathname.startsWith('/music-media/')) return false;
  const name = pathname.slice('/music-media/'.length);
  const file = soundFile.test(name) && join(folder, name);
  // A link that leads elsewhere is not one of our files.
  if (!file || await realpath(file).catch(() => null) !== file) json(response, 404, { error: 'Music file not found' });
  else await sendFile(request, response, file, name, searchParams);
  return true;
}
