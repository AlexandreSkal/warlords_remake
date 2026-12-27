// The picture of an upgrade in the game (T553): content/ui/pictures/<race>/<id>.png. By
// race, because two races can have the same research with another picture.
import { randomUUID } from 'node:crypto';
import { copyFile, mkdir, rename, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { picturesFolder } from './card-picture.js';

export const upgradeStage = 'upgrade';
export const cardFile = 'card.png';
const idPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

// `directory` is the folder of the art. A version somebody uploaded by hand has no id: it stays in the Hub.
export async function publishUpgrade(content, race, directory, slot, version) {
  const { id } = version.tool?.upgrade ?? {};
  if (!idPattern.test(id ?? '') || !version.files.some(file => file.name === cardFile)) return;
  const folder = join(picturesFolder(content), race);
  await mkdir(folder, { recursive: true });
  const temporary = join(folder, '.' + randomUUID() + '.tmp');
  try {
    await copyFile(join(directory, ...slot.split('/'), version.id, cardFile), temporary);
    await rename(temporary, join(folder, id + '.png'));
  } finally {
    await rm(temporary, { force: true });
  }
}
