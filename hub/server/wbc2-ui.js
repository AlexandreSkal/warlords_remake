// Reference: WBC2 > UI. Regions are hand-written in reverse-engineering/notes/wbc2-ui.json
// (committed); screenshots, sprites and hot keys come from <reference>/ui/, built by
// reverse-engineering/scripts/capture_ui.py and ignored by git.
import { readFile, realpath, stat } from 'node:fs/promises';
import { join, sep } from 'node:path';

const imageName = /^(?:sprites\/)?[A-Za-z0-9_-]+\.png$/;
const assetUrl = name => '/reference-assets/ui/' + name;

async function isFile(path) {
  try {
    return (await stat(path)).isFile();
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return false;
    throw error;
  }
}

async function readHotkeys(file) {
  try {
    const sections = JSON.parse(await readFile(file, 'utf8'));
    return Array.isArray(sections) ? sections : null;
  } catch (error) {
    if (error.code === 'ENOENT' || error instanceof SyntaxError) return null;
    throw error;
  }
}

export async function loadUiReference(notesFile, reference) {
  const document = JSON.parse(await readFile(notesFile, 'utf8'));
  const { width, height } = document.screen;
  const folder = join(reference, 'ui');
  const available = async name => typeof name === 'string' && imageName.test(name) && await isFile(join(folder, name));
  const screens = [];
  for (const screen of document.screens) {
    const sprites = [];
    for (const name of screen.sprites ?? []) if (await available(name)) sprites.push(assetUrl(name));
    screens.push({
      id: screen.id,
      title: screen.title,
      notes: screen.notes ?? '',
      frame: screen.frame ?? [0, 0, width, height],
      regions: screen.regions ?? [],
      image: await available(screen.image) ? assetUrl(screen.image) : null,
      fallback: await available(screen.fallback) ? assetUrl(screen.fallback) : null,
      sprites,
    });
  }
  let missing = true;
  try {
    missing = !(await stat(folder)).isDirectory();
  } catch (error) {
    if (!['ENOENT', 'ENOTDIR'].includes(error.code)) throw error;
  }
  return {
    observed: document.observed,
    screen: { width, height },
    screens,
    hotkeys: await readHotkeys(join(folder, 'hotkeys.json')),
    missing,
  };
}

// Serves /reference-assets/ui/<name>.png and /reference-assets/ui/sprites/<name>.png only.
export async function serveUiAsset(response, pathname, { reference, serve, json }) {
  const notFound = () => json(response, 404, { error: 'Image not found' });
  const name = pathname.slice('/reference-assets/ui/'.length);
  if (!imageName.test(name)) return notFound();
  try {
    const root = await realpath(join(reference, 'ui'));
    const file = await realpath(join(root, name));
    if (!file.startsWith(root + sep)) return notFound();
    return await serve(response, file, 'image/png');
  } catch (error) {
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) return notFound();
    throw error;
  }
}
