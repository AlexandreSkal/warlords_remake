#!/usr/bin/env node
// The pictures of the upgrades on the cards of the match (T553).
//   node hub/server/upgrade-cli.js list <race> [<building>] [--json]
//       every upgrade, the slot of its picture, whether it is made, and the WBC2 picture to draw from
//   node hub/server/upgrade-cli.js add <race> <building> <slot> <drawing> [--only] [--author a] [--note n] [--tool '{"provider":"..."}']
//       a square drawing without a number; puts it on every step that shares it and into the game;
//       --only: on this step alone
//   node hub/server/upgrade-cli.js share <race> <CODE> <drawing | race/building/upgrade/slot> [--title t] [--races a,b] [--tool ...]
//       for buildings without art (T625): one drawing on the cards of every race with the same WBC2 picture as CODE
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { reference, upgrades } from './picture-setup.js';

const text = { type: 'string' };
const { values, positionals: [command, race, unit, slot, file] } = parseArgs({ allowPositionals: true, options: { author: text, note: text, tool: text, json: { type: 'boolean' }, only: { type: 'boolean' }, title: text, races: text } });
try {
  if (command === 'list' && race) {
    const found = (await upgrades.overview()).races.find(entry => entry.id === race);
    if (!found) throw new Error('No upgrades for ' + race + '. Run reverse-engineering/scripts/build_upgrades.py first.');
    const buildings = found.buildings.filter(building => !unit || [building.unit, building.code].includes(unit));
    if (!buildings.length) throw new Error('No upgrades for ' + unit + '.');
    if (values.json) console.log(JSON.stringify(buildings, null, 1));
    else for (const building of buildings) {
      console.log((building.unit ?? building.code + ' (no art yet)') + ': ' + building.made + ' of ' + building.total);
      for (const item of building.items) {
        const first = building.items.find(other => other.same === item.same);
        console.log('  [' + { todo: ' ', retake: '!', done: 'x' }[item.state] + '] ' + item.slot + ' - ' + item.name + (item.effect ? ': ' + item.effect : '') + (first === item
          ? '\n      ' + join(reference, item.original.slice('/reference-assets/'.length)) : ' (the drawing of ' + first.slot + ')'));
      }
    }
  } else if (command === 'add' && file) {
    const done = await upgrades.add({ race, unit, slot, drawing: await readFile(file), only: values.only, author: values.author, note: values.note, tool: values.tool ? JSON.parse(values.tool) : {} });
    for (const entry of done) console.log(entry.slot + ' ' + entry.version + ' -> content/ui/pictures/' + race + '/' + entry.id + '.png');
  } else if (command === 'share' && slot) {
    const from = /^[a-z0-9-]+\/[a-z0-9-]+\/upgrade\/[a-z0-9-]+$/.test(slot) ? slot : null;
    const done = await upgrades.share({ race, code: unit, from, drawing: from ? null : await readFile(slot), title: values.title, races: values.races?.split(','), tool: values.tool ? JSON.parse(values.tool) : {} });
    console.log(unit + ': ' + done.map(entry => entry.race + '/' + entry.id).join(' '));
  } else throw new Error('Usage: upgrade-cli.js list <race> [<building>] [--json] | add <race> <building> <slot> <drawing> | share <race> <CODE> <drawing | race/building/upgrade/slot>');
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
