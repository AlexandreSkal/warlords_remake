#!/usr/bin/env node
// Makes the picture of a unit or building on the cards of the game, as the Hub does (T534).
//   node hub/server/picture-cli.js <race> <unit> --painted <drawing> [--author a] [--note n] [--tool '{"provider":"..."}']
//       a square painting, as the Dwarves have (T587): straight into the game
//   node hub/server/picture-cli.js <race> <unit> [--turn 0-360] [--up 0-90] [--clip idle] [--at 0-1]
import { readFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';
import { pictures } from './picture-setup.js';

const text = { type: 'string' };
const { values, positionals: [race, unit] } = parseArgs({ allowPositionals: true, options: { turn: text, up: text, clip: text, at: text, painted: text, author: text, note: text, tool: text } });
if (!unit) {
  console.error('Usage: picture-cli.js <race> <unit> [--turn 0-360] [--up 0-90] [--clip idle] [--at 0-1] | <race> <unit> --painted <drawing>');
  process.exit(1);
}
const { painted, author, note, tool, ...sides } = values;
const view = Object.fromEntries(Object.entries(sides).map(([name, value]) => [name, name === 'clip' ? value : Number(value)]));
try {
  if (painted) {
    const { id, name, version } = await pictures.paint({ race, unit, drawing: await readFile(painted), author, note, tool: tool ? JSON.parse(tool) : {} });
    console.log(name + ': picture/card ' + version + ' -> content/ui/pictures/' + id + '.png');
  } else {
    const made = await pictures.make({ race, unit, view });
    console.log(made.name + ': picture/card ' + made.version + ', for review in the Hub');
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
