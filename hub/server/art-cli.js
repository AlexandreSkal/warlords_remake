#!/usr/bin/env node
// Command line for the unit art pipeline (T129), used by agents and import scripts.
//   node hub/server/art-cli.js create <race> <unit> <name> [--unit-id <catalog id>] [--kind building] [--style <building style>]
//   node hub/server/art-cli.js set <race> <unit> [--kind unit|building|screen] [--unit-id <catalog id>] [--style <building style>]
//   node hub/server/art-cli.js title <race> <unit> <stage> <slot> <title>   (the name people see: option-a "Barro e Ferro")
//   node hub/server/art-cli.js add <race> <unit> <stage> <slot> <file> [--author a] [--note n] [--title <name of the slot>]
//        [--based-on vNNN] [--version vNNN] [--tool '{"provider":"tripo","task":"..."}']
//        [--from stage/slot@vNNN,...]   (what it was made from in other slots)
//        [--verdict pass|soft_fail|hard_fail] [--reason text]
//   node hub/server/art-cli.js link <race> <unit> <stage> <slot> <vNNN> [stage/slot@vNNN ...]   (none clears it)
//   node hub/server/art-cli.js approve <race> <unit> <stage> <slot> <vNNN> [--by reviewer --reason text]
//        (the reviewer approves only in a "Do everything" run of the owner, T650)
//   node hub/server/art-cli.js auto <race> <unit> end   (such a run is over: the reviewer approves no more)
//   node hub/server/art-cli.js request <race> <unit> <stage> <slot> <note> [--from vNNN]
//   node hub/server/art-cli.js delete <race> <unit> [<stage> <slot> [vNNN]]   (moves files to the trash)
//   node hub/server/art-cli.js step <race> <unit> [<step> [done|undo]] [--author a]   (no step lists the ten art steps)
//   node hub/server/art-cli.js step <race> <building> --level N   (what a level above the first still needs; nothing to mark)
//   node hub/server/art-cli.js style <race>   (how the race looks and the approved pictures to attach)
//   node hub/server/art-cli.js prompt <race> [--draft]   (the base prompt of the race, only when the owner approved it; --draft gives it anyway)
//   node hub/server/art-cli.js approve-prompt <race> --by reviewer --reason text   (only in a run of the whole race, T654)
//   node hub/server/art-cli.js race <race> done <base|tech|final> [--left text]   (a chat of such a run ends its part)
//   node hub/server/art-cli.js codes <race> <unit>   (the VA01 ids people use, with their slot@vNNN; fills the missing ones)
//   node hub/server/art-cli.js parts [<word> ...]   (models made already in every unit: sword, spear, horse; look before making one)
//   node hub/server/art-cli.js validate
// Uses HUB_CONTENT_DIR and HUB_ART_MEDIA_DIR like the Hub server.
import { createReadStream } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { addFile, approveVersion, codeVersions, createArt, deleteArt, linkVersion, listArt, readArt, requestVersion, setAuto, setStep, titleSlot, updateArt } from './art.js';
import { artSteps } from './art-steps.js';
import { loadRaceStyle } from './race-style.js';
import { madeParts } from './shared-parts.js';
import { approvePrompt, finishPart, loadReferenceBoard } from './race-reference.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const content = resolve(process.env.HUB_CONTENT_DIR || join(hub, '../content'));
const media = resolve(process.env.HUB_ART_MEDIA_DIR || join(content, '../../warlords-media'));

function parse(argv) {
  const positional = [];
  const options = {};
  for (let index = 0; index < argv.length; index += 1) {
    if (argv[index].startsWith('--')) options[argv[index].slice(2)] = argv[++index];
    else positional.push(argv[index]);
  }
  return { positional, options };
}

const { positional: [command, ...args], options } = parse(process.argv.slice(2));
try {
  if (command === 'create') {
    const [race, unit, name] = args;
    const art = await createArt(content, { race, unit, name, unitId: options['unit-id'], kind: options.kind, style: options.style });
    console.log('Created art for ' + race + '/' + art.unit + (art.style ? ', style ' + art.style : ''));
  } else if (command === 'set') {
    const [race, unit] = args;
    const art = await updateArt(content, { race, unit, kind: options.kind, unitId: options['unit-id'], style: options.style });
    console.log(art.name + ': ' + (art.kind ?? 'unit') + (art.unitId ? ', ' + art.unitId : '') + (art.style ? ', style ' + art.style : ''));
  } else if (command === 'title') {
    const [race, unit, stage, slot, title] = args;
    await titleSlot(content, { race, unit, stage, slot, title });
    console.log(stage + '/' + slot + ': ' + title);
  } else if (command === 'add') {
    const [race, unit, stage, slot, file] = args;
    if (!file) throw new Error('Usage: add <race> <unit> <stage> <slot> <file>');
    const art = await addFile({ content, media }, {
      race, unit, stage, slot, name: options.name ?? basename(file), data: createReadStream(file),
      author: options.author, note: options.note, title: options.title, basedOn: options['based-on'], version: options.version,
      sources: options.from?.split(','),
      tool: options.tool ? JSON.parse(options.tool) : null,
      verdict: options.verdict ? { result: options.verdict, reason: options.reason ?? '' } : null,
    });
    const target = art.slots[stage + '/' + slot];
    const version = options.version ?? target.versions.at(-1).id;
    const { code } = target.versions.find(entry => entry.id === version);
    console.log(stage + '/' + slot + ' ' + version + (code ? ' (' + code + ')' : '') + ' ' + basename(file));
  } else if (command === 'link') {
    const [race, unit, stage, slot, version, ...sources] = args;
    await linkVersion(content, { race, unit, stage, slot, version, sources });
    console.log(stage + '/' + slot + ' ' + version + ' from ' + (sources.join(', ') || 'nothing'));
  } else if (command === 'approve') {
    const [race, unit, stage, slot, version] = args;
    await approveVersion(content, { race, unit, stage, slot, version, by: options.by, reason: options.reason });
    console.log('Approved ' + stage + '/' + slot + ' ' + version + (options.by ? ' by the ' + options.by : ''));
  } else if (command === 'auto') {
    const [race, unit, action] = args;
    if (action !== 'end') throw new Error('Usage: auto <race> <unit> end. Only the owner starts it, in the Hub.');
    await setAuto(content, { race, unit, on: false });
    console.log('The reviewer approves nothing more of ' + race + '/' + unit);
  } else if (command === 'request') {
    const [race, unit, stage, slot, note] = args;
    await requestVersion(content, { race, unit, stage, slot, note, from: options.from });
    console.log('Requested a new version of ' + stage + '/' + slot);
  } else if (command === 'delete') {
    const [race, unit, stage, slot, version] = args;
    if (!unit || (stage && !slot)) throw new Error('Usage: delete <race> <unit> [<stage> <slot> [vNNN]]');
    await deleteArt({ content, media }, { race, unit, stage, slot, version });
    console.log('Deleted ' + (stage ? stage + '/' + slot + (version ? ' ' + version : '') : race + '/' + unit) + ' (moved to the trash)');
  } else if (command === 'step') {
    const [race, unit, step, action = 'done'] = args;
    if (!['done', 'undo'].includes(action)) throw new Error('Usage: step <race> <unit> [<step> [done|undo]]');
    const level = Number(options.level ?? 1);
    if (step && level !== 1) throw new Error('The steps of a level are not marked: they follow its files and approvals.');
    if (step) await setStep(content, { race, unit, step, done: action === 'done', by: options.author ?? 'agent' });
    const art = await readArt(content, { race, unit });
    const progress = art && await artSteps(content, art, level);
    if (!progress) throw new Error('No art steps for this unit.');
    console.log(art.name + (level === 1 ? '' : ' level ' + level) + ': ' + progress.done + ' of ' + progress.total + ' art steps');
    if (progress.converting) console.log('CONVERTS BUILDINGS: ' + progress.converting);
    for (const line of progress.reuse ?? []) console.log('REUSE ' + line);
    for (const entry of progress.steps) {
      const open = entry.id === progress.next;
      console.log((entry.state === 'done' ? '[x] ' : '[ ] ') + entry.id + ' - ' + entry.name +
        (open ? ' <- ' + entry.state + (entry.missing.length ? ', missing: ' + entry.missing.join('; ') : ', ready to mark') : ''));
    }
  } else if (command === 'style') {
    const [race] = args;
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(race ?? '')) throw new Error('Usage: style <race>');
    const result = await loadRaceStyle(content, race);
    if (!result) throw new Error('No art style for ' + race + ': write content/art/' + race + '/style.json first.');
    const { style, references } = result;
    console.log([style.name + ': ' + style.summary, style.basis, '', 'Body', ...style.body.map(entry => '- ' + entry.name + ': ' + entry.value),
      '', 'Face', ...(style.face?.map(entry => '- ' + entry.name + ': ' + entry.value) ??
        ['NO FACE GUIDE: write "face" and "sources" in content/art/' + race + '/style.json before the next concept or portrait ("Faces" in art/pipeline/README.md)']),
      ...(style.sources ? ['', 'Sources, look at them before a prompt', ...style.sources.map(entry => '- ' + entry.name + ' (' + (entry.file ?? entry.url) + '): ' + entry.take)] : []),
      '', 'Colours', ...style.palette.map(entry => '- ' + entry.name + ' ' + entry.hex + ': ' + entry.use),
      '', 'Rules', ...style.rules.map(entry => '- ' + entry.name + ': ' + entry.text),
      ...(style.buildingStyles ? ['', 'Building styles, attach only buildings of the one you work in', ...style.buildingStyles.map(entry => '- ' + entry.id + ', ' + entry.name + ': ' + entry.summary)] : []),
      '', 'Approved units, attach as style references',
      ...references.flatMap(unit => unit.images.map(image => '- ' + unit.name + (unit.style ? ', ' + unit.style : '') + ' ' + unit.version + ': ' + join(content, image.path)))].join('\n'));
  } else if (command === 'prompt') {
    const [race] = args;
    const { approved, board } = await loadReferenceBoard({ content }, race);
    if (!board.prompt) throw new Error('No base prompt for ' + race + ': write it on /races/' + race + '/reference first.');
    if (!approved && !Object.hasOwn(options, 'draft')) throw new Error('The base prompt of ' + race + ' is not approved by the owner: /races/' + race + '/reference. Use --draft only for proofs.');
    console.log(board.prompt);
  } else if (command === 'approve-prompt') {
    if (options.by !== 'reviewer') throw new Error('Usage: approve-prompt <race> --by reviewer --reason text. The owner approves in the Hub.');
    await approvePrompt({ content }, args[0], { by: options.by, reason: options.reason });
    console.log('Approved the base prompt of ' + args[0] + ' by the reviewer');
  } else if (command === 'race') {
    const [race, action, part] = args;
    if (action !== 'done' || !part) throw new Error('Usage: race <race> done <base|tech|final> [--left text]. Only the owner starts it, in the Hub.');
    await finishPart({ content }, race, part, options.left);
    console.log(race + ': ' + part + ' is done' + (options.left ? ', left: ' + options.left : ''));
  } else if (command === 'codes') {
    const [race, unit] = args;
    const { art, given } = await codeVersions(content, { race, unit });
    for (const [key, slot] of Object.entries(art.slots)) {
      for (const version of slot.versions) {
        console.log((version.code ?? '-').padEnd(6) + key + '@' + version.id + (version.id === slot.approved ? ' approved' : ''));
      }
    }
    console.log(given + ' new');
  } else if (command === 'parts') {
    const found = await madeParts(content, media, args);
    for (const part of found) {
      console.log(part.art + ' ' + part.ref + (part.approved ? ' (approved)' : ' (in review)') + (part.note ? ': ' + part.note : ''));
      console.log('  picture: ' + (part.picture ?? 'none, render the model') + '\n  model: ' + part.model);
    }
    if (!found.length) console.log('Nothing made' + (args.length ? ' with ' + args.join(' or ') + '. Try other names, or no word for all of them.' : ' yet.'));
  } else if (command === 'validate') {
    const units = await listArt(content);
    const broken = units.filter(unit => unit.error);
    for (const unit of broken) console.log(unit.race + '/' + unit.unit + ': ' + unit.error);
    console.log(units.length + (units.length === 1 ? ' unit' : ' units') + ', ' + (broken.length ? broken.length + ' with problems' : 'no problems'));
    if (broken.length) process.exitCode = 1;
  } else {
    throw new Error('Commands: create, set, title, add, link, approve, auto, request, delete, step, style, prompt, approve-prompt, race, codes, parts, validate.');
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
