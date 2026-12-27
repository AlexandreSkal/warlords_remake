#!/usr/bin/env node
// Makes the picture of a unit or building on the cards of the game, as the Hub does (T534).
//   node hub/server/picture-cli.js <race> <unit> [--turn 0-360] [--up 0-90] [--clip idle] [--at 0-1]
import { parseArgs } from 'node:util';
import { pictures } from './picture-setup.js';

const text = { type: 'string' };
const { values, positionals: [race, unit] } = parseArgs({ allowPositionals: true, options: { turn: text, up: text, clip: text, at: text } });
if (!unit) {
  console.error('Usage: picture-cli.js <race> <unit> [--turn 0-360] [--up 0-90] [--clip idle] [--at 0-1]');
  process.exit(1);
}
const view = Object.fromEntries(Object.entries(values).map(([name, value]) => [name, name === 'clip' ? value : Number(value)]));
try {
  const made = await pictures.make({ race, unit, view });
  console.log(made.name + ': picture/card ' + made.version + ', for review in the Hub');
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
