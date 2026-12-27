// The voices of this checkout, for the server and the command line (T267).
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadContent } from './files.js';
import { createVoices } from './voice.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
export const content = resolve(process.env.HUB_CONTENT_DIR || join(hub, '../content'));
export const voices = createVoices({
  content,
  media: resolve(process.env.HUB_ART_MEDIA_DIR || join(content, '../../warlords-media')),
  reference: resolve(process.env.HUB_REFERENCE_DIR || join(hub, '../reverse-engineering/extracted')),
  python: process.env.HUB_VOICE_PYTHON || join(homedir(), '.local/opt/warlords/voice/.venv/bin/python'),
  script: join(hub, '../art/pipeline/voice/reshape_original.py'),
  designs: () => loadContent(content),
});
