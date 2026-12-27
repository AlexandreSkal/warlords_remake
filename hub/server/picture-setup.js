// The pictures of this checkout, for the server and the command line (T534).
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadContent } from './files.js';
import { createPictures } from './pictures.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
export const content = resolve(process.env.HUB_CONTENT_DIR || join(hub, '../content'));
export const pictures = createPictures({
  content,
  media: resolve(process.env.HUB_ART_MEDIA_DIR || join(content, '../../warlords-media')),
  reference: resolve(process.env.HUB_REFERENCE_DIR || join(hub, '../reverse-engineering/extracted')),
  blender: process.env.HUB_BLENDER || 'blender',
  script: join(hub, '../art/pipeline/tools/unit_picture.py'),
  designs: () => loadContent(content),
});
