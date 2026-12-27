// The pictures the game shows on its cards (T533): content/ui/pictures/<id>.png, with the
// pose and side of each in pictures.json. An approval in the Hub is what changes them (T534).
import { copyFile, readFile, rename, unlink } from 'node:fs/promises';
import { randomUUID } from 'node:crypto';
import { join } from 'node:path';
import { writeJson } from './files.js';

export const pictureSlot = 'picture/card';
export const pictureFile = 'card.png';
export const picturesFolder = content => join(content, 'ui/pictures');
const listName = 'pictures.json';
const idPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

export async function loadPictures(content) {
  try {
    return JSON.parse(await readFile(join(picturesFolder(content), listName), 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return { format: 'warlords-pictures', version: 1, size: 256, pictures: {} };
    throw error;
  }
}

// `directory` is the folder of the art. A picture somebody drew by hand carries no
// id of the game, so it stays in the Hub.
export async function publishPicture(content, directory, version) {
  const { id, ...recipe } = version.tool?.picture ?? {};
  if (!idPattern.test(id ?? '') || !version.files.some(file => file.name === pictureFile)) return;
  const folder = picturesFolder(content);
  const list = await loadPictures(content);
  await writeJson(folder, listName, { ...list, pictures: { ...list.pictures, [id]: recipe } });
  const temporary = join(folder, '.tmp-' + randomUUID());
  try {
    await copyFile(join(directory, ...pictureSlot.split('/'), version.id, pictureFile), temporary);
    await rename(temporary, join(folder, id + '.png'));
  } finally {
    await unlink(temporary).catch(error => { if (error.code !== 'ENOENT') throw error; });
  }
}
