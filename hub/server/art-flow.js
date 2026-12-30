// Where a unit is in its art flow and what the owner can press next (T176).
// The steps come from the standards; a stage here is what one Claude run does
// before the owner looks again.
import { assembledOf, conceptOf, levelOf, levelsOf, levelSteps, levelText } from '../public/building-levels.js';
import { approvedConcept, isFresh, isPortraits, levelProgress, stepProgress } from './art-steps.js';

export const stages = [
  { id: 'options', name: 'Options', steps: ['options'], launch: 'Create three concepts', redo: 'Three other concepts' },
  { id: 'concept', name: 'Concept', steps: ['concept'], launch: 'Refine this one', redo: 'Change the concept' },
  { id: 'views', name: 'Views', steps: ['gear', 'views', 'construction'], launch: 'Make the views', redo: 'Redo the views' },
  { id: 'model', name: '3D', steps: ['tripo', 'light'], launch: 'Make the 3D model', redo: 'Redo the 3D model' },
  { id: 'rig', name: 'Rig', steps: ['blender'], launch: 'Join and rig it', redo: 'Redo the rig' },
  { id: 'animation', name: 'Animation', steps: ['animation'], launch: 'Animate it', redo: 'Redo the animation' },
  // The owner's last look is in the game, so this stage ends with an approval (T371).
  { id: 'game', name: 'Unreal', steps: ['unreal', 'audit', 'game'], launch: 'Add it to Unreal', redo: 'Redo it in Unreal' },
];

// What a button says when it makes something else for a building (T229).
const buildingLabels = {
  views: { launch: 'Make the sides and stages', redo: 'Redo the sides and stages' },
  animation: { launch: 'Make the construction animation', redo: 'Redo the construction animation' },
};
const isBuilding = art => art.kind === 'building';
// And for a screen of the game (T538).
const screenLabels = {
  options: { launch: 'Draw three options', redo: 'Three other options' },
  concept: { name: 'Design', launch: 'Refine this one', redo: 'Change the design' },
  game: { launch: 'Build it in Unreal', redo: 'Redo it in Unreal' },
};
export const isScreen = art => art.kind === 'screen';
// The pictures behind the panels of the match, one set for each civilization (T551): a screen that belongs to a race.
export const isPanels = art => isScreen(art) && art.race !== 'ui' && !isPortraits(art);
// And for a level above the first (T372).
const levelLabels = {
  concept: { launch: 'Make the concept', redo: 'Change the concept' },
  upgrade: { views: { launch: 'Make the four sides', redo: 'Redo the four sides' }, animation: { launch: 'Make the upgrade animation', redo: 'Redo the upgrade animation' } },
  size: { views: buildingLabels.views, animation: { launch: 'Make the return animation', redo: 'Redo the return animation' } },
};
const levelStages = levels => stages.map(stage => ({ ...stage, ...(levelLabels[levels.kind][stage.id] ?? levelLabels[stage.id]) }));
const stagesOf = art => {
  const labels = isBuilding(art) ? buildingLabels : isScreen(art) ? screenLabels : {};
  return stages.map(stage => ({ ...stage, ...labels[stage.id] }));
};

const joined = text => 'Approve and ' + text[0].toLowerCase() + text.slice(1);
export const usable = slot => slot?.versions.filter(version => version.verdict?.result !== 'hard_fail') ?? [];
// Pictures from Blender have other names (T371).
export const shownInGame = version => version.files.some(file => /^in-(game|match)/.test(file.name));
export const isOption = key => /^concept\/option-[a-z0-9]+$/.test(key);

const wholeConcept = key => key === conceptOf(levelOf(key));

// What the owner accepts by going on from a stage. model/assembled waits for the check in the game.
const accepts = {
  views: key => (key.startsWith('concept/') && !wholeConcept(key) && !isOption(key)) || key.startsWith('views/'),
  model: key => key.startsWith('model/') && !/^model\/(level-\d+-)?assembled/.test(key),
  rig: key => key.startsWith('rig/'),
  animation: key => key.startsWith('animation/'),
};
export function acceptedBy(stage, art, level = 1) {
  return Object.entries(art.slots).filter(([key]) => levelOf(key) === level && accepts[stage]?.(key)).flatMap(([key, slot]) => {
    const latest = slot.versions.at(-1);
    return slot.status === 'review' && latest && latest.verdict?.result !== 'hard_fail' && latest.id !== slot.approved
      ? [{ key, version: latest.id }] : [];
  });
}

// The version the owner can approve in the game, once that is all that is left. Before
// the import model/assembled holds pictures from Blender, so a picture of the game must be there.
function finishable(stage, art, assembledKey) {
  const slot = art.slots[assembledKey];
  const latest = usable(slot).at(-1);
  const missing = stage.steps.flatMap(step => step.missing);
  if (!missing.length) return usable(slot).find(version => version.id === slot.approved) ?? null;
  const shown = latest && shownInGame(latest);
  return shown && slot.status !== 'retake' && missing.every(text => text === assembledKey + ': not approved') ? latest : null;
}

// { stages: [{ id, name, state }], action }. Actions: launch { stage }, pick
// { options }, approve { version, stage }, finish { version } or end.
// `levelled` is { level, levels, base } for a level above the first.
export function flowOf(progress, art, levelled = null) {
  const conceptKey = conceptOf(levelled?.level ?? 1);
  const assembledKey = assembledOf(levelled?.level ?? 1);
  const own = (levelled ? levelStages(levelled.levels) : stagesOf(art)).map(stage => ({ ...stage, steps: progress.steps.filter(step => stage.steps.includes(step.id)) }))
    .filter(stage => stage.steps.length);
  const made = stage => stage.steps.every(step => step.state === 'done' || (stage.id !== 'game' && !step.missing.length));
  const found = own.findIndex(stage => !made(stage));
  const now = found < 0 ? own.length : found;
  const next = own[now];
  const previous = own[now - 1];
  let action = { type: 'end' };
  if (next?.id === 'concept') {
    const latest = usable(art.slots[conceptKey]).at(-1);
    const chosen = latest && latest.id !== art.slots[conceptKey].approved && art.slots[conceptKey].status !== 'retake'
      && isFresh(latest, levelled?.base);
    action = chosen ? { type: 'approve', stage: own[now + 1].id, key: conceptKey, version: latest.id, label: joined(own[now + 1].launch) }
      : levelled ? { type: 'launch', stage: 'concept', label: next.launch }
      : { type: 'pick', stage: 'concept', label: next.launch, options: Object.entries(art.slots).filter(([key]) => isOption(key)).flatMap(([key, slot]) => {
        const version = usable(slot).at(-1);
        return version ? [{ key, version: version.id, title: slot.title ?? 'Option ' + key.slice('concept/option-'.length).toUpperCase() }] : [];
      }).sort((a, b) => a.key.localeCompare(b.key)) };
  } else if (next?.id === 'game' && finishable(next, art, assembledKey)) {
    action = { type: 'finish', stage: 'game', key: assembledKey, version: finishable(next, art, assembledKey).id, label: 'Approve it in the game' };
  } else if (next) {
    action = { type: 'launch', stage: next.id,
      label: ['options', 'concept', undefined].includes(previous?.id) ? next.launch : joined(next.launch) };
  }
  // "Not good" goes back to what is on the table: the concept or the game while it waits for approval.
  const table = ['approve', 'finish'].includes(action.type) ? next : previous;
  return {
    stages: own.map(({ id, name }, index) => ({ id, name, state: index < now ? 'done' : index === now ? 'now' : 'todo' })),
    action: { ...action, ...(table ? { redo: { stage: table.id, label: table.redo } } : {}) },
  };
}

// What the level below must have before an upgraded level takes a stage: it is made from it.
const below = { concept: 'concept', views: 'views', model: 'model', animation: 'model', game: 'game' };
const belowNames = { concept: 'approved concept', views: 'four sides', model: '3D model', game: 'approval in the game' };

// A set of portraits is finished when each one is approved (T700). Its other actions: each { options }, those
// that wait for the owner, and asked { slots }, those with a request for a new version.
function portraitsFlow(art) {
  const slots = Object.entries(art.slots).filter(([key, slot]) => isOption(key) && usable(slot).length).sort(([a], [b]) => a.localeCompare(b));
  const options = slots.filter(([, slot]) => !['approved', 'retake'].includes(slot.status))
    .map(([key, slot]) => ({ key, version: usable(slot).at(-1).id, title: slot.title ?? key.slice('concept/'.length) }));
  const asked = slots.filter(([, slot]) => slot.status === 'retake').map(([key]) => key);
  const done = slots.length && !options.length && !asked.length;
  return {
    stages: [{ id: 'portraits', name: 'Portraits', state: done ? 'done' : 'now' }],
    action: done ? { type: 'end' } : asked.length && !options.length ? { type: 'asked', stage: 'portraits', slots: asked } : { type: 'each', stage: 'portraits', options },
  };
}

// The flow of the building and, when it has levels, one for each: { level, stages,
// action }. `action.along` are the levels above that can go in the same run, in
// order, and `action.wait` says what must be made first when it goes alone.
export function levelFlows(standard, art) {
  if (isPortraits(art)) return portraitsFlow(art);
  const first = flowOf(stepProgress(standard, art), art);
  const levels = levelsOf(standard, art);
  if (!levels) return first;
  // The concept of level 1 the owner is about to approve counts already.
  const base = first.action.type === 'approve' ? usable(art.slots[first.action.key]).at(-1) : approvedConcept(art);
  const flows = [{ level: 1, ...first }];
  for (let level = 2; level <= levels.count; level += 1) {
    flows.push({ level, ...flowOf(levelProgress(levels, art, level, base), art, { level, levels, base }) });
  }
  const isMade = (level, id) => flows[level - 1].stages.find(stage => stage.id === id).state === 'done';
  const wait = (level, id, together = []) => {
    // A mine is not made from the one below: only the look of level 1 counts.
    const [source, needed] = levels.kind === 'size' ? [1, 'concept'] : [level - 1, below[id]];
    return isMade(source, needed) || together.includes(source) ? null : 'Level ' + source + ' needs its ' + belowNames[needed] + ' first.';
  };
  for (const flow of flows) {
    const { action, level } = flow;
    action.along = [];
    if (action.type === 'end') continue;
    const blocked = level > 1 && wait(level, action.stage);
    if (blocked) action.wait = blocked;
    for (const { level: number, action: other } of flows.slice(level)) {
      if (!['launch', 'approve'].includes(other.type) || other.stage !== action.stage
        || wait(number, other.stage, [level, ...action.along.map(entry => entry.level)])) break;
      action.along.push({ level: number, type: other.type, ...(other.key ? { key: other.key, version: other.version } : {}) });
    }
  }
  return { ...first, levels: flows };
}

// The three concepts have fixed roles, always in the same slots (owner, T233).
const detailsFile = art => 'art/concepts/' + art.race + '/' + art.unit + '/wbc2-details.md';
const optionRoles = art => [
  '',
  '',
  'First look at the WBC2 original enlarged (portrait and game frames of its reference sheet; for a building, its pictures) and write `' + detailsFile(art) + '`: a numbered list of every visible part from top to bottom, front and back, with its shape, colour, material, place and size. Do not skip small things such as shoulder pads, trims, spikes, buckles or bare feet. Say which 3 to 6 details identify it, and mark what the picture does not show clearly as a guess.',
  '',
  'All three options must be recognised at once as this WBC2 original. They are not three unrelated ideas:',
  '- `concept/option-a`, "Fiel": as close to the original as possible. Every detail of the list is there, with the same shapes, places, colours, weapon and proportions; nothing added, removed or swapped. Where the race style says something else, the original wins. Only the picture quality changes: realistic materials instead of pixels, and the team colour is our blue.',
  '- `concept/option-b`, "Nosso estilo": the best replica for Warlords in your judgement. Same design and every identifying detail, redrawn with the body, materials and palette of the race style. Change a detail only for the style, for reading it from the game camera or for 3D and animation.',
  '- `concept/option-c`, "Moderna": your own proposal, faithful but modern: what this original would be if it were designed today. Keep the role, the outline, the type of weapon and the identifying details; the cut, construction and secondary parts may be new.',
  '',
  'Copy the list into each image prompt, part by part, saying for each one: keep, adapt (how) or replace (by what); in option A all of them are keep. Attach the enlarged original and say it is the DESIGN to follow; the approved units give only realism, light and, in B and C, the race style. Never tell the image tool that the original gives only the role or the outline. Save the prompts beside the list.',
  '',
  'Then check each picture against the list, part by part. A missing or changed part in option A, or a missing identifying detail in B or C, is an error: fix it, or write it in the verdict as `soft_fail`. Start each slot title with its role, like "Fiel: Corrente e Lã". In the summary say what B and C changed and why, and which one you recommend.',
].join('\n');
const keepDetails = art => ' If `' + detailsFile(art) + '` exists, check the result against it: no detail the picked option has may be lost.';

// How both kinds end: the primary checkout has the owner's game, and Content/ is not in git.
const inGame = ' If it is in the game already, do not import it again: do only what is missing. Import it in the primary checkout too, because `Content/` is not in git, and test there as AGENTS.md says; first check that no Unreal is open there, and never close the owner\'s. If one is open, say in the summary what is left to do. Then add a new version of `model/assembled` with pictures from a real match in the game camera, beside other units: `in-game.png`, `in-match.png` and a short film `in-game.mp4`. The names must start with `in-game` or `in-match`: the Hub then asks the owner to approve it.';

const goals = {
  options: `Make the three options of the first step (\`concept/option-a\`, \`-b\`, \`-c\`; for a new round use new versions of the same slots): three versions of the WBC2 original with the fixed roles below, each with \`sheet.png\` and \`in-game.png\`, never merged. Read \`node hub/server/art-cli.js style <race>\` and art/pipeline/styles first; if the race has no style yet, say in the summary which look you propose.`,
  concept: 'Refine the option the owner picked into `concept/character`: strict front in full detail, with its `in-game.png`, linked to the option with `--from`.',
  views: 'From the approved `concept/character`, make what the art flow asks up to the views: the T-pose body without gear, each gear piece alone and the four sides of each. Check that the sides match.',
  model: 'From the views, make the high detail models in Tripo and then the light model within the limits of the standard.',
  rig: 'Bake, join and rig the light model on the shared skeleton, as step 7 says.',
  animation: 'Make the animations the art flow asks for, looking at the WBC2 original for the character of the movement, and reuse clips of units with the same skeleton when they fit.',
  game: 'Put the unit in the Unreal game: the steps `unreal` and `audit`. Write `unreal/units/<unit>.json`, export and import it with its far versions and clips, and add it to `art` in `content/art/unit-standard.json`, as "Light units" in `unreal/NOTES.md` says; the match finds it by that file. Run `art/pipeline/tools/ue_unit_audit.py`, leave no warning and commit `content/art/unreal-units.json`; mark `unreal`, but not `audit`, which is the owner\'s.' + inGame,
};

// The Dwarf Citadel is the building that went through all of it (T171, T173, T183).
const buildingGoals = {
  options: `Make the three options of the first step (\`concept/option-a\`, \`-b\`, \`-c\`; for a new round use new versions of the same slots): three versions of the WBC2 original with the fixed roles below, level 1 only, with room to grow. First make the scale guide of this building from plain blocks in the game camera, as \`art/concepts/dwarves/citadel/scale/blockout.py\` does, and give it to every option. Each option has \`sheet.png\` (front, front and back from the game camera) and \`in-game.png\` with units of the race at the size of the guide, never merged. Read \`node hub/server/art-cli.js style <race>\` and art/pipeline/styles first; if the race has no style yet, say in the summary which look you propose.`,
  concept: 'Refine the option the owner picked into `concept/character`: the finished building, `sheet.png` and `in-game.png` as in the options, linked to the option with `--from`. Keep its wall detail and its size in the scale guide.',
  views: 'From the approved `concept/character`, first the four sides of the finished building (`views/body`), then the foundation and the half-built stage: `concept/stage-1` and `concept/stage-2`, each with `sheet.png` and `in-game.png`, and their four sides, `views/stage-1` and `views/stage-2`. Same footprint and same wall material in all of them. Check that the sides match.',
  model: 'From the sides, make the high detail model of the finished building in Tripo (`model/body`), then the light one within the limits of the standard (`model/light`). Cut `model/stage-1` and `model/stage-2` from the light one, so the walls line up, with the scaffolding and the crane. Start from the scripts in `art/models/dwarves/citadel/`.',
  animation: 'Make `animation/construction`: from empty ground to the finished building through the stages, in the game camera, driven by one progress number, so it can stop at any moment and run backwards. Start from the scripts in `art/models/dwarves/citadel/`.',
  game: 'Put the building in the Unreal game: the step `game`. Follow "Buildings: the Dwarf Citadel" in `unreal/NOTES.md`: at least three versions by distance, the construction driven by `Progress`, the team colour when it has an owner, and simple shapes for units to walk round. `unreal/scripts/blender/export_fortress.py` and `unreal/scripts/ue/import_building.py` were written for the Citadel: make them serve this building too without changing the Citadel. The match shows `/Game/Warlords/<Name>/BP_<Name>`, the name in `content/balance/` without spaces (`WarBuildingLook::ClassOf`); check that it does. Test building it, or for one that is never built its return or arrival. Add its stages as `in-game-stages.png`. Do not mark the step: it is the owner\'s.' + inGame,
};

// The orders for levels above the first (T372). `n` stands for the number of each.
const levelGoals = {
  concept: { all: '`concept/level-n`, with `sheet.png` (front, front and back from the game camera) and `in-game.png`, as the concept of level 1 has. Draw it from the approved `concept/character` (attach it, and link it with `--from`), with the same materials, camera, light and size of the units. The WBC2 picture of that level gives the design: add its visible parts to `wbc2-details.md` first, and say what is new against the level below. Put all the levels side by side before you finish: each must be told apart from above at once.' },
  views: { all: 'from the approved `concept/level-n`, the four sides of the finished level in `views/level-n`, at the scale of `views/body`. If the concept shows only the game camera, take the sides that are not seen from the sides of the level below and from the WBC2 picture, and say what is a guess.',
    size: 'Then its ruin and its half restored stage, `concept/level-n-stage-1` and `concept/level-n-stage-2`, each with `sheet.png` and `in-game.png`, and their four sides, `views/level-n-stage-1` and `views/level-n-stage-2`, as level 1 has them.' },
  model: { all: 'from the sides, the high detail model in Tripo (`model/level-n`) and the light one within the limits of the standard (`model/level-n-light`). Start from the scripts of level 1 in `art/models/`.',
    upgrade: 'Build it on the light model of the level below: the walls that stay are the same walls at the same place, so nothing jumps when the level changes.',
    size: 'Cut `model/level-n-stage-1` and `model/level-n-stage-2` from the light one, as in level 1.' },
  animation: { upgrade: '`animation/level-n-upgrade`: from the finished level below to the finished level n, in the game camera, with scaffolding and the crane only where it changes. The rest stands and stays in use. One progress number drives it, so it can stop at any moment and run backwards when the upgrade is cancelled.',
    size: '`animation/level-n-construction`: the return of the mine from its ruin to the finished level n, as in level 1, driven by one progress number.' },
  game: { all: 'put level n in the Unreal game, as "Buildings: the Dwarf Citadel" in `unreal/NOTES.md` says for level 1: at least three versions by distance, the team colour and simple shapes for units to walk round. `WarBuildingLook::ClassOf` finds one look for each kind of building: when it does not choose by level yet, make it do so, so that the match shows each level with its own look, and level 1 as before.',
    upgrade: 'Test an upgrade in a match, by its screen button and by its key: the animation follows the progress, a cancelled upgrade goes back, and the new level stands at the end.',
    size: 'Test a mine of this level on the map: converted, razed and back.',
    end: 'Do not mark or approve anything.' + inGame.replaceAll('`model/assembled`', '`model/level-n-assembled`') },
};

// A screen of the game (T538): layouts drawn in HTML, then built in Unreal.
const screenStates = ' One picture at 1920x1080 for each state of the screen, all in one version and with the same names in every option: `hero.jpg` (nothing open) first, then the army and each pop-up. Draw them in HTML as art/concepts/ui/hud/README.md says, check that no text is cut and measure how much of the battlefield is covered.';
const screenGoals = {
  options: 'make three options for this screen (`concept/option-a`, `-b`, `-c`; for a new round use new versions of the same slots). They are three different layouts, each with a name as its slot title and its strong and weak point in the note.' + screenStates,
  more: 'draw one more option for this screen, beside those that are there: take the next free letter (`concept/option-<letter>`), give it a name as its slot title and change none of the others.' + screenStates,
  concept: 'refine the option the owner picked into `concept/character`, linked to it with `--from`, with what the owner asked for in the notes and requests.' + screenStates,
  game: 'build the approved `concept/character` in the Unreal game, in the screen of the match (`Game/Hud/`, read `Source/WarlordsSpike/Game/README.md`). Places and keys come from `content/ui/layout.json`, and every number from the match. Write the tests first: each action works by click and by its key, as AGENTS.md says. Rules of the match do not change to fit a picture: when the design shows something the game does not have yet, leave it out and say so in the summary. Build and test in the primary checkout too, but never close the owner\'s Unreal. Then add a version of `model/assembled` with pictures from a real match, one for each state, with names that start with `in-match`: the Hub then asks the owner to approve it.',
};

// The backgrounds of a civilization (T551): only what is behind the words changes.
const panelRules = ' The places, sizes and words of the approved match HUD stay as they are: only the pictures behind them change. They are faded and always darker than the words on them; names and numbers come first, and nothing bright or busy is under a text. Put them on the mock-up as art/concepts/ui/hud/README.md says ("Panel backgrounds"), one picture at 1920x1080 for each state, all in one version: `hero.jpg` first, then `army`, `citadel`, `armory`, `build`, `spells` and `hero-sheet`. Look at the ones other civilizations have (`content/art/*/hud-panels/`): this one must be told apart from them at once.';
const panelGoals = {
  options: 'make three options for the panel backgrounds of this civilization (`concept/option-a`, `-b`, `-c`; for a new round use new versions of the same slots). They are three different motifs taken from its own buildings, materials and beliefs, as the sun in the stone gate is for the Dwarves, each with a name as its slot title.' + panelRules,
  more: 'draw one more option for the panel backgrounds of this civilization, beside those that are there: take the next free letter (`concept/option-<letter>`), give it a name as its slot title and change none of the others.' + panelRules,
  concept: 'refine the option the owner picked into `concept/character`, linked to it with `--from`, with what the owner asked for in the notes and requests.' + panelRules,
  game: 'put the approved `concept/character` in the Unreal game: the panels of the match (`Game/Hud/`, read `Source/WarlordsSpike/Game/README.md`) show the backgrounds of the civilization of the player, and the plain ones when it has none yet. The pictures go to `content/ui/art/panels/<race>/`. The words of the panels must be as easy to read as in the design, at 1280x720 and 1920x1080. Write the tests first. Build and test in the primary checkout too, but never close the owner\'s Unreal. Then add a version of `model/assembled` with pictures from a real match, one for each state, with names that start with `in-match`: the Hub then asks the owner to approve it.',
};

export function levelOrders(art, { stage, slot, level, along, levels }) {
  if (!levels) return '';
  const numbers = [level, ...along];
  const above = numbers.filter(number => number > 1);
  const code = number => (art.unitId ?? art.unit).slice(0, -1).toUpperCase() + (number - 1);
  if (stage === 'options') return 'This building grows to ' + levels.count + ' levels, and WBC2 has a picture of each (' + code(1) + ' to ' + code(levels.count) + '). Draw only level 1, but look at all of them, so that the others can follow from it on the same plot.';
  const rule = levels.kind === 'size' ? 'This mine has ' + levels.count + ' levels: fixed sizes on the map. It never changes level, so there is nothing to upgrade.'
    : 'This building has ' + levels.count + ' levels. Only level 1 is built; the others are never built from nothing: each is the level below, raised on the same plot.';
  if (slot) return level > 1 ? rule + ' This is level ' + level + ' of ' + levels.count + ' (`' + code(level) + '` in WBC2).' : '';
  if (!above.length) return rule + ' Do only level 1 in this run.';
  const goal = levelGoals[stage];
  return [
    (level === 1 ? 'In the same run, after level 1, also make ' : 'Goal: make ') + levelText(above) + '. ' + rule,
    'For each of them, where n is its number: ' + [goal.all, goal[levels.kind], goal.end].filter(Boolean).join(' '),
    'WBC2 pictures: ' + above.map(number => 'level ' + number + ' `' + code(number) + '`').join(', ') + '. Slots to fill: ' + above.flatMap(number =>
      levelSteps(levels, number).filter(step => stages.find(entry => entry.id === stage).steps.includes(step.id)).flatMap(step => step.needs.map(need => '`' + need.slot + '`'))).join(', ') + '.',
    'Work from the lowest level up, and add and commit each level as soon as it is ready, so that a run that stops half way loses nothing. If a change here touches a level above that exists already, say in the summary which one should be redone.',
  ].join('\n');
}

// What spells summon (T238, T240): what it is, and what its stages and animation are.
const summoned = {
  bwic: ['It is one section of wall made of ice, from Ice magic, to block the way, without door, tower or people on it. It stands alone, on 3 by 2 cells, and must also look right beside another one. It must read as ice from above at once, also on snow.',
    'stage 1 is the first ice coming out of the ground, stage 2 is the wall half grown, and the construction animation is that growth'],
  bwbr: ['It is a bramble of thorns, from Nature magic, to block the way, on 2 by 2 cells: a thick tangle of thorny branches, not masonry. It must also look right beside another one, and must not be mistaken for a bush or tree of the map.',
    'stage 1 is the first shoots coming out of the ground, stage 2 is the bramble half grown, and the construction animation is that growth'],
  bmbp: ['It is a magic circle on the ground, on 3 by 3 cells, with candles around it and a dark glow rising from the middle, from Necromancy magic: Undead raised near it come with more experience. Units do not come out of it. It must be told apart at once from the Circle of Power (`circle-of-power`), its sister: look at that one in `content/art/common/` first if it exists. The glow is an effect that moves: keep it out of the solid model.',
    'stage 1 is the circle being drawn on the ground, stage 2 is the circle whole with the candles unlit, and the construction animation is that summoning, until the glow rises'],
  bmcp: ['It is a square stone platform with a magic circle, on 3 by 3 cells, with a small post of light on each corner, from Summoning magic: creatures summoned near it come with more experience. Units do not come out of it. It must be told apart at once from the Black Portal (`black-portal`), its sister: look at that one in `content/art/common/` first if it exists. The light is an effect that moves: keep it out of the solid model.',
    'stage 1 is the stone coming out of the ground, stage 2 is the platform whole with the lights off, and the construction animation is that summoning, until the lights come on'],
};

// Buildings that are not built by a race: the ones of Common (temples, mines (T231),
// quest buildings (T234), guardians, what spells summon) and the spider eggs of the
// Dark Elves (T237).
export function specialNotes(art) {
  if (!isBuilding(art)) return '';
  if (art.unitId === 'bmeg') {
    return 'These are not a building but a clutch of eggs on the ground, small, on one cell. The Queen Spider of the Dark Elves lays them in a unit she killed and they hatch into Spiders. Nobody builds them: no foundation, walls or door, and one level only. They must match the Queen Spider and the Spider: look at both in the WBC2 reference and at their art in `content/art/dark-elves/` if it exists. Leave a small spot for the colour of the owner. In place of building work, stage 1 is the eggs just laid, stage 2 is half grown, and the construction animation is that growth, without builders, scaffolding or crane.';
  }
  if (art.race !== 'common') return '';
  const neutral = 'It belongs to no race: a neutral place, without emblem, people or building style of a race. Take the scale from an approved unit of any race.';
  const owned = ' Any race can take it: leave one clear spot for the colour of its owner.';
  const returns = ' stage 1 is the ruin, stage 2 is half restored, and the construction animation is that return, without builders, scaffolding or crane.';
  if (['bmsh', 'bzma'].includes(art.unitId)) {
    return neutral + ' It is one of the two places where heroes receive quests (`shrine` and `mausoleum`), found on the map, never built and owned by nobody, so it has no team colour. It must stand out as a place to visit, and the two must be told apart from above at once. In place of building work,' + returns;
  }
  if (art.unitId === 'bzpy') { // T253
    return neutral + ' It is a great stepped pyramid with stairs up to a door and an obelisk on each corner, found on the map, never built and owned by nobody, so it has no team colour. It is the largest of the neutral places, 12 by 11 cells: take that into the scale guide. WBC2 calls it a ruin but draws it whole, so finish it whole. It gives no quest in WBC2; do not invent a use for it. It must be told apart from above at once from the `shrine` and the `mausoleum`. In place of building work,' + returns;
  }
  if (/^br[gsmc]\d$/.test(art.unitId ?? '')) {
    return neutral + owned + ' It is a mine: found on the map and converted, never built. When it is razed it comes back by itself, so for a mine' + returns
      + ' The four mines (`gold-mine`, `quarry`, `ore-mine`, `crystal-mine`) are one family that must be told apart from above at once by what they give: look at the ones already in `content/art/common/` first.';
  }
  if (/^bwg[csi]$/.test(art.unitId ?? '')) {
    return neutral + ' Leave one clear spot for the colour of the player who summoned it. It is a guardian: a statue on a pedestal that stays in its place and shoots bolts of energy, summoned by magic or placed on the map, never built, with one level only. The WBC2 data calls it a golem, but it is not one of the golems of the Dark Dwarves, which are units that walk: they must not be mistaken for each other. Make clear where the bolt leaves from. In place of building work, stage 1 is the pedestal with the first pieces, stage 2 is the statue half formed, and the construction animation is the summoning, without builders, scaffolding or crane. The three guardians (`clay-guardian`, `stone-guardian`, `iron-guardian`, from weakest to strongest) are one family that must be told apart from above at once by material and strength: look at the ones already in `content/art/common/` first.';
  }
  if (summoned[art.unitId]) {
    const [what, growth] = summoned[art.unitId];
    return neutral + ' Leave one small clear spot for the colour of the player who summoned it. ' + what + ' It is summoned by magic for some minutes, never built, with one level only. In place of building work, ' + growth + ', which runs backwards when the magic ends, without builders, scaffolding or crane.';
  }
  return neutral + owned;
}

// The style of the base this building is made in (T369), from building-styles.js.
export function styleNotes(style) {
  if (!style) return '';
  return [
    'Building style: **' + style.name + '** (`' + style.id + '`). ' + style.summary + ' Every picture and model of this run stays in this style, including all three options when you make them; where the roles or the race style say another material, this wins.',
    style.follow.length ? 'Buildings of the same style, to look like one base: ' + style.follow.map(art => '`' + art + '`').join(', ') + '. Look at their concepts first and attach them as the reference for materials.' : 'This is the first building of the style.',
    style.elsewhere.length ? 'The same building exists in another style: ' + style.elsewhere.map(other => '`' + other.art + '` (' + other.style + ')').join(', ') + '. Take only its size and footprint from it, never its look, and do not change its art. In Unreal the match shows one style of a building: import this one beside the other, under a name of its own, never over it, and ask the owner which one the match shows.' : '',
  ].filter(Boolean).join(' ');
}

// What every run is told, whatever it makes. `extra` is one more line for some.
export const ownerNote = note => note ? 'Owner\'s note:\n"""\n' + note.replaceAll('"""', '\'\'\'') + '\n"""' : '';

// The rules of every chat the Hub starts: `first` lines, then these. `stop` says who approves and where it stops.
export const workRules = (first, stop, end = '') => [
  'How to work:',
  ...[first].flat().map(line => '- ' + line),
  '- Then reserve your task with `agents/new-task.sh claude <slug>`: it gives the number, the branch and your own worktree. Never pick a number yourself; if it fails, do not go on in a folder that exists. Work there and merge into main as review.',
  '- ' + stop,
  '- The owner is on the phone. Decide what you can by the documents and ask only when you cannot go on.',
  '- After the merge and the push, delete the scratch files this session made, and only those ("Scratch files" in agents/README.md). When the owner approves and the task is `done` and pushed, run `agents/finish-task.py T<n>` from the primary checkout: it removes the worktree.',
  '- Finish with a short summary in Portuguese: what to look at and what to decide.' + end,
];

// What one stage of a unit or building orders, whoever approves it.
export const stageGoal = (art, stage) => (isPanels(art) ? panelGoals[stage] : (isBuilding(art) ? buildingGoals : goals)[stage] + (stage === 'options' ? optionRoles(art) : stage === 'concept' ? keepDetails(art) : ''));

const ownerApproves = 'Never approve for the owner. ';
export function howToWork(art, { level = 1, extra = '' } = {}) {
  const where = art.race + '/' + art.unit;
  return workRules([
    'Follow AGENTS.md, agents/profiles/claude-manual.md (section "Runs from the Hub") and art/pipeline/README.md, section 0' + (isBuilding(art) ? ', "Buildings"' : isPanels(art) ? ', "Panel backgrounds"' : isScreen(art) ? ', "Screens"' : '') + '. Start with `node hub/server/art-cli.js step ' + art.race + ' ' + art.unit + (level > 1 ? ' --level ' + level : '') + '`.',
    ...(isPanels(art) ? ['The look of the civilization: `node hub/server/art-cli.js style ' + art.race + '`; without a style yet, take it from its WBC2 reference and its approved art.'] : []),
    ...(!art.kind || art.kind === 'unit' ? ['Every image prompt of a person of the race, not of a beast or a machine, starts with the output of `node hub/server/art-cli.js prompt ' + art.race + '`, whole and unchanged: the base prompt of the race the owner approved. If the command stops, and the race has no approved unit yet, make no picture: write the reference first ("Reference first" in art/pipeline/README.md) and end there. If the race has approved units, go on with its style and say in the summary that the base prompt waits.'] : []),
    ...(extra ? [extra] : []),
    'The Hub wrote the owner\'s decisions into this checkout. First commit the pending changes of `content/art/' + where + '` on main, and only those.' + (extra ? '' : ' By pressing the button the owner accepted the stages before this one, and the Hub marked their steps.'),
  ], ownerApproves + 'Stop when this stage is in the Hub for review; the owner starts the next one there.',
  ' Name each version by its code, like VA02 (`node hub/server/art-cli.js codes ' + art.race + ' ' + art.unit + '`).');
}

// `converting` comes from the unit standard, for units that take over buildings (T608).
export function convertingNotes({ converting, stage, slot }) {
  if (!converting || (slot && !/^(concept|rig|animation)\//.test(slot))) return '';
  return converting + (stage === 'animation' && !slot ? ' If the other clips are there and accepted, make only what is missing. If the unit is in the game already, import the clip too: `convert` in its file in `unreal/units/`.' : '')
    + (stage === 'game' && !slot ? ' Name the clip `convert` in its file in `unreal/units/`, and see it play in a match while the unit converts a mine.' : '');
}

// What it shares with other units (T645); sounds, card pictures and effects share nothing.
export function reuseNotes({ reuse, slot }) {
  if (!reuse?.length || (slot && !/^(concept|views|model|rig|animation)\//.test(slot))) return '';
  return 'Reuse, do not make again what exists ("Shared parts" in art/pipeline/README.md):\n' + reuse.map(line => '- ' + line).join('\n');
}

// The prompt of one run. `note` is what the owner typed; everything else is ours.
export function buildPrompt(art, { upgrades = '', stage, option, slot, version, note, redo, more, level = 1, along = [], levels = null, style, converting = '', reuse = [] }) {
  const name = (levels && level > 1 ? levelStages(levels) : stagesOf(art)).find(entry => entry.id === stage)?.launch ?? slot;
  const where = art.race + '/' + art.unit;
  const named = levels && (level > 1 || along.length) ? ', ' + levelText([level, ...along]) : '';
  const extra = slot || isScreen(art) ? '' : stage === 'options' ? optionRoles(art) : stage === 'concept' ? keepDetails(art) : '';
  const own = isPanels(art) ? panelGoals : isScreen(art) ? screenGoals : isBuilding(art) ? buildingGoals : goals;
  const what = more ? 'one more option' : slot ? 'new version of ' + slot : (redo ? 'redo, ' : '') + name[0].toLowerCase() + name.slice(1);
  return [
    art.name + (style ? ', ' + style.name : '') + ' (' + art.race + ')' + named + ': ' + what,
    '',
    'The owner pressed a button in the Warlords Hub for `' + where + '`' + (isBuilding(art) ? ' (a building)' : isPanels(art) ? ' (the panel backgrounds of a civilization)' : isScreen(art) ? ' (a screen of the game)' : '') + '. This is an owner request.',
    '',
    level > 1 && !slot ? '' : 'Goal: ' + (slot ? 'make a new version of `' + slot + '`' + (version ? ', starting from ' + version : '') + ', following the owner\'s note. Change nothing else.' : own[more ? 'more' : stage] + extra),
    levelOrders(art, { stage, slot, level, along, levels }),
    specialNotes(art),
    convertingNotes({ converting, stage, slot }),
    reuseNotes({ reuse, slot }),
    styleNotes(style),
    slot?.startsWith('voice/') ? 'This is sound, not a picture. Read art/pipeline/voice/README.md first: start from the WBC2 lines and `content/voice/recipe.json`, change only this unit, and put every line in one new version of `voice/lines`, each beside its original. Compare lengths and words with the original, because you cannot hear.' : '',
    upgrades,
    slot?.startsWith('picture/') ? 'This is the picture on the cards of the game, always our 3D model, whole and transparent, close to the pose and side of the WBC2 picture. Read "The picture on the cards" in art/pipeline/README.md and make it with `node hub/server/picture-cli.js ' + art.race + ' ' + art.unit + '` and its options; if the note asks for more than a pose, a side or a height, change `art/pipeline/tools/unit_picture.py` without changing the pictures of the others.' : '',
    option ? 'The owner picked `' + option + '`.' : '',
    redo ? 'The owner did not accept what is there. Make new versions' + (stage === 'options' && !isScreen(art) ? ' with the same three roles; first look for details that were lost.' : '; do not repeat the same idea.') : '',
    ownerNote(note),
    '',
    ...howToWork(art, { level }),
  ].filter((line, index, all) => line || all[index - 1]).join('\n');
}
