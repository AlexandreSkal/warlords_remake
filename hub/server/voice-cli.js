#!/usr/bin/env node
// Makes the voice of units with art, as the Hub button does (T267).
//   node hub/server/voice-cli.js <race> <unit>
//   node hub/server/voice-cli.js --all      (every unit with art that waits for one)
import { listArt, readArt } from './art.js';
import { voices, content } from './voice-setup.js';

const [race, unit] = process.argv.slice(2);
if (!race || (race !== '--all' && !unit)) {
  console.error('Usage: voice-cli.js <race> <unit> | --all');
  process.exit(1);
}
const loaded = await voices.load();
for (const entry of race === '--all' ? await listArt(content) : [{ race, unit }]) {
  const art = entry.error ? null : await readArt(content, entry);
  const now = art && await voices.stateOf(art, loaded);
  if (race === '--all' && now?.state !== 'todo') {
    console.log((entry.name ?? entry.unit) + ': ' + (now ? now.state : 'no lines'));
    continue;
  }
  try {
    const made = await voices.make(entry);
    console.log(made.name + ': ' + made.lines + ' lines, ' + made.version);
  } catch (error) {
    console.error(entry.unit + ': ' + error.message);
    process.exitCode = 1;
  }
}
