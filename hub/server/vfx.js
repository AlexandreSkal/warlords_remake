// The special effects of a unit (T531): a track of its own beside the art flow, as
// the voice is. `vfx/concept` is how the effect looks and `vfx/attack` is the effect
// in Unreal, up close. `units` of an effect in content/effects/library.json says who
// uses it; an effect without that list (blood, death) belongs to no unit.
import { howToWork, shownInGame, usable } from './art-flow.js';

export const conceptSlot = 'vfx/concept';
export const attackSlot = 'vfx/attack';
const assembledSlot = 'model/assembled';
const nameOf = art => art.race + '/' + art.unit;

export const isVfxSlot = slot => String(slot).startsWith('vfx/');

// The effect with this id when a unit can take it, else null.
export function effectFor(effects, id) {
  const effect = Object.hasOwn(effects, id) ? effects[id] : null;
  return effect?.state === 'made' && Array.isArray(effect.units) ? effect : null;
}

// { stages, used, inGame, action }. Actions: start, approve { version }, launch
// { version }, finish { version, assembled } or end. `wait` says why Unreal cannot
// go on yet; `assembled` is the new film of the unit that is approved along.
export function vfxOf(art, effects = {}) {
  const used = Object.entries(effects).filter(([, effect]) => effect.units?.includes(nameOf(art))).map(([id, { name }]) => ({ id, name }));
  const inGame = usable(art.slots[assembledSlot]).some(shownInGame);
  const concept = usable(art.slots[conceptSlot]).at(-1);
  const attack = usable(art.slots[attackSlot]).at(-1);
  const answer = (first, second, action) => ({ stages: [{ id: 'concept', name: 'Concept', state: first }, { id: 'unreal', name: 'Unreal', state: second }], used, inGame, action });
  // The newer of the two is on the table: an effect that was linked needs no concept.
  if (concept && !(attack && attack.created >= concept.created)) {
    const slot = art.slots[conceptSlot];
    if (slot.status === 'retake') return answer('now', 'todo', { type: 'start' });
    const approved = slot.approved === concept.id;
    return answer(approved ? 'done' : 'now', approved ? 'now' : 'todo', { type: approved ? 'launch' : 'approve', key: conceptSlot, version: concept.id,
      label: approved ? 'Make it in Unreal' : 'Approve and make it in Unreal',
      ...(inGame ? {} : { wait: art.name + ' is not in Unreal yet.' }) });
  }
  // Grey when the unit took an effect without a concept of its own.
  const drawn = concept ? 'done' : 'todo';
  if (attack) {
    const slot = art.slots[attackSlot];
    if (slot.status === 'retake') return answer(drawn, 'now', { type: 'start' });
    if (slot.approved === attack.id) return answer(drawn, 'done', { type: 'end' });
    // A unit nobody approved in the game yet is approved by its own flow.
    const model = art.slots[assembledSlot];
    const film = usable(model).at(-1);
    const along = model?.approved && model.status === 'review' && film.id !== model.approved && shownInGame(film);
    return answer(drawn, 'now', { type: 'finish', key: attackSlot, version: attack.id, assembled: along ? film.id : null, label: 'Approve the effect' });
  }
  return used.length ? answer('todo', 'done', { type: 'end' }) : answer('todo', 'todo', { type: 'start' });
}

const conceptGoal = '`vfx/concept`: how the effect looks, before anything is made in Unreal. `sheet.png` shows its moments in order from left to right (how it is born at the unit, how it travels, how it hits, what it leaves behind), at one scale and beside the unit. `in-game.png` shows it at its strongest in the game camera, in a battle. Use the approved pictures of the unit and link them with `--from`. It must read at once from the game camera, never look wider than what it really hits, and be possible with what `UWarEffects` draws (puffs, marks on the ground, trails, light) or with a small addition to it.';

const unrealRules = [
  'How effects work here: read "Effects" in `unreal/NOTES.md` and `Game/Effects/WarEffects.h`. Effects only listen to the match. What a unit shoots comes from `content/mechanics/missile-flight.json`, and its kind also sets rules: speed, arc and who is hurt. Change no damage, speed, range or area to get a look. When the look must differ from the kind, let the effect be chosen by unit in `content/effects/settings.json`. Other units keep the effect they have.',
  'Test first, as AGENTS.md says, and leave the frame time of a battle as it was. The effect leaves from the right place of the unit (mouth, bow, barrel) on the right frame of its attack.',
  'Content and code of Unreal go into the primary checkout too: build and test there with `unreal/scripts/build_and_test.sh Warlords.Game`; first check that no Unreal is open there, and never close the owner\'s. If one is open, say in the summary what is left to do.',
];
const resultRules = 'Then show it in one new version of each: `vfx/attack` with `effect.mp4` (the effect up close, at least two shots) and `effect.png` (its best frame)'
  + ', and `model/assembled` with the pictures and the film of the unit made again from a real match with this effect: `in-game.png`, `in-match.png` and a short `in-game.mp4` of the attack. The names must start with `in-game` or `in-match`. The model and the clips of the unit do not change.';

// The prompt of one run. order: { stage: vfx-concept | vfx-unreal, effect?, version?, note? } or { slot, version, note }.
// `effect` is an entry of the library with its id.
export function buildVfxPrompt(art, { stage, effect, slot, version, note, again, used = [] }) {
  const where = nameOf(art);
  const unreal = stage === 'vfx-unreal' || (slot && slot !== conceptSlot);
  const what = slot ? 'new version of ' + slot : !unreal ? 'concept of a new effect' : effect ? 'use the effect ' + effect.name : 'make its effect in Unreal';
  const goal = slot ? 'make a new version of `' + slot + '`' + (version ? ', starting from ' + version : '') + ', following the owner\'s note.' + (unreal ? '' : ' It is ' + conceptGoal)
    : !unreal ? 'make a new effect for the attack of this unit, only as pictures. ' + conceptGoal
    : effect ? 'give this unit the effect "' + effect.name + '" (`' + effect.id + '` in `content/effects/library.json`), which exists in Unreal' + (effect.units.length ? ' and is used by ' + effect.units.map(unit => '`' + unit + '`').join(', ') : '') + '. Fit its size, place and timing to this unit.'
    : 'make in Unreal the effect the owner approved, `' + conceptSlot + '@' + version + '`, for the attack of this unit.';
  const record = effect ? ' Add `' + where + '` to `units` of `' + effect.id + '` in `content/effects/library.json`, and take it out of the effect it had before.'
    : ' Keep `content/effects/library.json` true: a new effect gets its own entry, with its film in `effects/` of the media folder and its still in `content/effects/stills/`, and `units` of each entry lists who uses it (`' + where + '` in one place for its attack).';
  return [
    art.name + ' (' + art.race + '), VFX: ' + what,
    '',
    'The owner pressed a button in the Warlords Hub for the special effects of `' + where + '`' + (art.kind === 'building' ? ' (a building)' : '') + '. This is an owner request.',
    '',
    'Goal: ' + goal,
    ...(unreal ? [...unrealRules, resultRules + record] : []),
    used.length && !slot ? 'Now it uses ' + used.map(entry => '"' + entry.name + '" (`' + entry.id + '`)').join(', ') + '.' : '',
    again ? 'The owner did not accept the effect that is there. Look at it first and do not repeat the same idea.' : '',
    note ? 'Owner\'s note:\n"""\n' + note.replaceAll('"""', '\'\'\'') + '\n"""' : '',
    '',
    ...howToWork(art, { extra: 'The effects are a track beside the art flow: mark no art step.' + (unreal ? '' : ' Another run may be working on this unit now: touch only `' + conceptSlot + '` and do not commit the files of that run.') }),
  ].filter((line, index, all) => line || all[index - 1]).join('\n');
}
