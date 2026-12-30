// "Do everything" (T650): one chat takes a unit or building from where it is to the
// Unreal game, with voice, picture, upgrades and effects. After each result a reviewer
// agent that did not make it approves it in the place of the owner, or sends it back.
import { convertingNotes, isPanels, levelOrders, ownerNote, reuseNotes, specialNotes, stageGoal, styleNotes, workRules } from './art-flow.js';
import { upgradesAlong } from './upgrades.js';
import { attackSlot, conceptGoal, conceptSlot, resultRules, unrealRules } from './vfx.js';

const isBuilding = art => art.kind === 'building';
const open = part => Boolean(part) && part.state !== 'done';
// The levels of a building that still need this stage; [1] for what has no levels.
const levelsLeft = (flows, id) => (flows.levels ?? [{ level: 1, ...flows }]).filter(({ stages }) => stages.some(stage => stage.id === id && stage.state !== 'done')).map(({ level }) => level);

// What a run would still do, by name; empty when all is done, null for a screen that belongs to no race.
// `flows` is what levelFlows() says and `beside` what stands beside the stages.
export function leftOf(art, flows, { voice, picture, upgrades, vfx } = {}) {
  if (art.kind === 'screen' && !isPanels(art)) return null;
  const stages = flows.stages.filter(({ id }) => levelsLeft(flows, id).length).map(({ name }) => name);
  // Many units have no effect at all, so one nobody began keeps no finished unit open.
  const effect = vfx?.stages.some(({ state }) => state === 'now') || (stages.length && vfx?.stages.every(({ state }) => state === 'todo'));
  return [...stages, ...(open(voice) ? ['Voice'] : []), ...(open(picture) ? ['Picture'] : []), ...(open(upgrades) ? ['Upgrades'] : []), ...(effect ? ['VFX'] : [])];
}

// Before the parts are drawn and paid for: what exists already (T653).
const reuseCheck = () => [
  'Reuse check, before the pieces are drawn (Views) and again before the first Tripo model: list every part of the approved concept (body, mount, saddle, weapon, shield, headgear, wheels and so on). For each one look at the `REUSE` lines and at `node hub/server/art-cli.js parts <word> ...`, which finds the models made for every unit, with other names too (sword, blade; spear, pike, lance). Then propose: `reuse` as it is, `adapt` in Blender (scale, colour, texture, a piece added or taken off), or `new`, with the model you start from.',
  'A new `art-reviewer` gets this list with the pictures as a "reuse check", and looks for itself for what you missed. Only what it leaves as `new` is drawn from nothing or sent to Tripo. A part that is in use already costs no credits; small and simple gear is made in Blender when nothing fits.',
  'What the unit looks like comes first: the parts that identify it in WBC2 and in the approved concept are not swapped for something else to save. A reused or adapted part goes into the slot of this unit as usual, with where it came from in `--tool` (`{"reused":"<race>/<unit> model/<part>@vNNN"}`), and the other unit is not changed. Put the list in the task file, and in the summary say what was reused and what was made new.',
].join(' ');

// `left` comes from leftOf(); `whole` is one more rule when the whole race is made (T654); `levels`, `style`, `converting` and `reuse` are what every run is told.
export function buildAutoPrompt(art, { flows, left, levels = null, style, converting = '', reuse = [], note = '', whole = '' }) {
  const panels = isPanels(art);
  const where = art.race + '/' + art.unit;
  const name = art.race + ' ' + art.unit;
  const stages = flows.stages.map(stage => ({ ...stage, numbers: levelsLeft(flows, stage.id) })).filter(({ numbers }) => numbers.length);
  const orders = stages.map(({ id, name: title, numbers: [level, ...along] }) => [
    title + ': ' + (level === 1 ? stageGoal(art, id) : ''), levelOrders(art, { stage: id, level, along, levels })].filter(Boolean).join('\n'));
  const beside = {
    Voice: '`HUB_REFERENCE_DIR=<primary checkout>/reverse-engineering/extracted node hub/server/voice-cli.js ' + name + '`, as art/pipeline/voice/README.md says; then `voice/lines` is reviewed. You cannot hear: compare words, lengths and loudness with the originals, and say in the summary that no person heard it.',
    Picture: 'the picture on the cards, painted as "The picture on the cards" in art/pipeline/README.md says, with the place of its class: `node hub/server/picture-cli.js ' + name + ' --painted <drawing>`. It goes into the game at once, so the reviewer sees the drawing before that command; approve `picture/card` after it.',
    Upgrades: upgradesAlong(art),
    VFX: 'the effects of its attack and spells, only if it has any: `reverse-engineering/notes/effects.md` says what WBC2 shows. Use an effect of `content/effects/library.json` when one fits. Otherwise first ' + conceptGoal + ' Once `' + conceptSlot + '` is approved and the unit is in Unreal, make it there. ' + unrealRules.join(' ') + ' ' + resultRules
      + ' Keep `content/effects/library.json` true: who uses each effect is in `units`. If it needs none, say so in the summary and make nothing for `' + attackSlot + '`.',
  };
  return [
    art.name + (style ? ', ' + style.name : '') + ' (' + art.race + '): do everything, up to the Unreal game',
    '',
    'The owner pressed "Do everything" in the Warlords Hub for `' + where + '`' + (isBuilding(art) ? ' (a building)' : panels ? ' (the panel backgrounds of a civilization)' : '') + '. This is an owner request: finish all that is left in this one chat, without waiting for the owner between the stages. Still open: ' + left.join(', ') + '.',
    '',
    whole,
    whole ? '' : null,
    'Who approves: in this run, and only for `' + where + '`, the reviewer takes the place of the owner. Where an order below or a document says that the owner picks, approves or marks something, or that you stop for review, the reviewer decides and you go on. For each result:',
    '1. Check it yourself first, with the tools of its step.',
    '2. Start the subagent `art-reviewer` anew (Agent tool; it is in `.claude/agents/art-reviewer.md`; if that type is not offered, give a general agent that file as its role). Tell it only the unit, the stage, the slots with their versions, the paths and the owner\'s note. Do not tell it your opinion. You never review your own work, and no result goes on without a `pass`.',
    '3. `pass`: write it down with `node hub/server/art-cli.js approve ' + name + ' <stage> <slot> <vNNN> --by reviewer --reason "<why it passes, from the reviewer>"`, then mark the step with `step ' + name + ' <step> --author reviewer`. Of the three options the reviewer picks one; when two are as good, the closer to WBC2 wins.',
    '4. `fail`: make a new version that answers each finding and review that one. After two failed new versions of the same thing stop trying: go on with what does not depend on it, and leave it for the owner with the findings.',
    '',
    'What is there already and waits for approval goes to the reviewer first; do not make it again if it passes. Open requests of the owner on the cards are orders too.',
    ...(!panels && stages.some(({ id }) => ['views', 'model'].includes(id)) ? [reuseCheck()] : []),
    ...(panels ? [] : ['Tripo credits: the owner allowed what this unit needs. Make each high detail model once, and a second time only after the reviewer refused it. ' + (whole ? 'Never go beyond that and never buy anything: leave it for the owner.' : 'Stop and ask before anything beyond that, and before you buy anything.')]),
    ...(isBuilding(art) || panels ? [] : ['Base prompt of the race: every image prompt of a person of the race, not of a beast or a machine, starts with `node hub/server/art-cli.js prompt ' + art.race + '`, whole and unchanged. While the owner has not approved it use `--draft`; without one write the reference first ("Reference first" in art/pipeline/README.md). The reviewer does not approve the base prompt: it is of the whole race. Say in the summary that it waits.']),
    '',
    'The orders of each stage, in this order:',
    '',
    ...orders.flatMap(text => [text, '']),
    ...['Upgrades', 'Voice', 'Picture', 'VFX'].filter(part => left.includes(part)).flatMap(part => [part + ': ' + beside[part], '']),
    specialNotes(art),
    convertingNotes({ converting, stage: 'animation' }),
    reuseNotes({ reuse }),
    styleNotes(style),
    ownerNote(note),
    '',
    ...workRules([
      'Follow AGENTS.md, agents/profiles/claude-manual.md (sections "Runs from the Hub" and "Do everything") and art/pipeline/README.md, section 0' + (isBuilding(art) ? ', "Buildings"' : panels ? ', "Panel backgrounds"' : '') + '. Start with `node hub/server/art-cli.js step ' + name + '`.',
      'The Hub wrote the owner\'s permission into this checkout. First commit the pending changes of `content/art/' + where + '` on main, and only those.',
    ], 'Merge into main and push after every stage that passed, not only at the end: the owner follows it in the Hub, and a run that stops halfway loses nothing. Write what is done and what is next in the task file: this chat is long. Do not end your turn before the end, only to ask something: the Hub takes an ended turn for a finished run and offers its buttons again. If an Unreal is open in the primary checkout, do everything else first and look again; never close the owner\'s.',
    ' Name each version by its code, like VA02 (`node hub/server/art-cli.js codes ' + name + '`), and say what the reviewer refused, what is left and what only a person can judge.'),
    '- The last commit ends the permission: `node hub/server/art-cli.js auto ' + name + ' end`. Do it too when you stop because something failed twice.',
  ].filter(line => line !== null).filter((line, index, all) => line || all[index - 1]).join('\n');
}
