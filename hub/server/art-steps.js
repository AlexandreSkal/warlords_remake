// How far a unit is in the art flow (T155). The ten steps and what each one
// needs are in content/art/unit-standard.json; who marked a step done is in the
// `steps` of the unit's art.json. A step counts only when the ones before it
// count, and the steps after the concept are about one approved concept.
import { conceptOf, levelSteps, levelsOf } from '../public/building-levels.js';
import { portraitsUnit } from './hero-bodies.js';
import { reuseOf } from './shared-parts.js';
import { converts, loadStandards } from './unit-standard.js';

const usable = slot => slot?.versions.filter(version => version.verdict?.result !== 'hard_fail') ?? [];

export function approvedConcept(art, level = 1) {
  const slot = art.slots[conceptOf(level)];
  return slot?.versions.find(version => version.id === slot.approved) ?? null;
}

// Made after `concept` of that level. An older version still counts when it is linked to it.
export const isFresh = (version, concept, level = 1) => !concept || version.created > concept.created
  || Boolean(version.sources?.includes(conceptOf(level) + '@' + concept.id));

function missingSlot(art, { slot: key, count, approved }, concept, level) {
  if (count) {
    const prefix = key.replace('*', '');
    const slots = Object.entries(art.slots).filter(([name, slot]) => name.startsWith(prefix) && usable(slot).length).map(([, slot]) => slot);
    // Once the owner approved one there is nothing left to choose from (T241).
    if (slots.some(slot => slot.status !== 'retake' && usable(slot).some(version => version.id === slot.approved))) return null;
    const found = slots.length;
    return found < count ? key + ': ' + found + ' of ' + count : null;
  }
  const slot = art.slots[key];
  let versions = usable(slot);
  if (!versions.length) return key + ': not made yet';
  if (approved) versions = versions.filter(version => version.id === slot.approved);
  if (!versions.length) return key + ': not approved';
  return versions.some(version => isFresh(version, concept, level)) ? null : key + ': older than the approved concept';
}

function missingInUnreal(art, step, need, concept, { audited, units }) {
  const mine = units.filter(unit => unit.art === art.race + '/' + art.unit);
  if (!mine.length) return 'Not in the Unreal audit';
  if (concept && !(audited > concept.created)) return 'The Unreal audit is older than the approved concept';
  const problems = mine.flatMap(unit => unit.problems).filter(problem => need === 'clean' || problem.step === step.id).length;
  return problems ? 'The Unreal audit still has ' + problems + (problems === 1 ? ' warning' : ' warnings') : null;
}

// What a step needs from this art: some clips are only for the units that convert buildings (T608).
const needsOf = (standard, art, step) => step.needs.filter(need => need.for !== 'converters' || converts(standard, art));

export function stepProgress(standard, art) {
  const concept = approvedConcept(art);
  const conceptIndex = standard.steps.findIndex(step => step.id === 'concept');
  let reached = true;
  const steps = standard.steps.map((step, index) => {
    const later = index > conceptIndex;
    const mark = art.steps?.[step.id];
    const missing = needsOf(standard, art, step).map(need => (need.unreal
      ? missingInUnreal(art, step, need.unreal, concept, standard)
      : missingSlot(art, need, later ? concept : null))).filter(Boolean);
    // The options may be deleted once one was chosen; anything else must still be there.
    const holds = mark && (index < conceptIndex || !missing.length) && (!later || mark.concept === concept?.id);
    let state = 'todo';
    if (reached) state = holds ? 'done' : mark ? 'redo' : 'next';
    if (state !== 'done') reached = false;
    const { id, name, tool, rule } = step;
    return { id, name, tool, rule, state, missing: state === 'done' ? [] : missing,
      ...(state === 'done' ? { date: mark.done, by: mark.by } : {}) };
  });
  const reuse = reuseOf(standard.shared, art);
  return {
    done: steps.filter(step => step.state === 'done').length,
    total: steps.length,
    next: steps.find(step => step.state !== 'done')?.id ?? null,
    concept: concept?.id ?? null,
    ...(reuse.length ? { reuse } : {}),
    ...(standard.converting && converts(standard, art) ? { converting: standard.converting } : {}),
    steps,
  };
}

// The steps of a level above the first (T372). Nobody marks them: a step is done
// when what it needs is there. The concept of a level is made from `base`, a
// concept of level 1; what follows is about the approved concept of the level.
export function levelProgress(levels, art, level, base) {
  const concept = approvedConcept(art, level);
  let reached = true;
  const steps = levelSteps(levels, level).map(({ needs, ...step }) => {
    const missing = needs.map(need => (step.id === 'concept'
      ? missingSlot(art, need, base, 1) : missingSlot(art, need, concept, level))).filter(Boolean);
    const state = !reached ? 'todo' : missing.length ? 'next' : 'done';
    if (state !== 'done') reached = false;
    return { ...step, state, missing };
  });
  return { done: steps.filter(step => step.state === 'done').length, total: steps.length,
    next: steps.find(step => step.state !== 'done')?.id ?? null, concept: concept?.id ?? null, steps };
}

// Whether the owner's approvals alone complete a step (T371): everything it needs is
// here and the newest version of each slot is approved. A slot that a later step
// wants approved, like model/assembled, waits for that step.
export function approvedStep(standard, art, id) {
  const index = standard.steps.findIndex(step => step.id === id);
  const waits = key => standard.steps.slice(index + 1).some(step => step.needs.some(need => need.approved && need.slot === key));
  return needsOf(standard, art, standard.steps[index]).every(need => need.unreal || need.count || waits(need.slot) || art.slots[need.slot]?.status === 'approved');
}

// Buildings have their own steps (T173): no T-pose, gear or rig.
export const standardFor = (standards, art) => standards[art.kind ?? 'unit'] ?? null;

// The faces a player can choose for a hero (T598): a set, not options of one design, so no steps (T700).
export const isPortraits = art => art.kind === 'screen' && art.unit === portraitsUnit;

// Null when the content has no standard, and for portraits.
export async function artSteps(content, art, level = 1) {
  if (isPortraits(art)) return null;
  const standard = standardFor(await loadStandards(content), art);
  if (!standard || level === 1) return standard && stepProgress(standard, art);
  const levels = levelsOf(standard, art);
  return levels && level <= levels.count ? levelProgress(levels, art, level, approvedConcept(art)) : null;
}
