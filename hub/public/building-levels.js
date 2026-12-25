// The levels of a building (T372). Level 1 uses the plain slots; what belongs to
// a level above it starts with its number: concept/level-2, model/level-2-light.
// No DOM here: the server reads this file too.
export const levelOf = key => Number(/^[a-z]+\/level-(\d+)(?:-|$)/.exec(key)?.[1] ?? 1);
export const conceptOf = level => (level === 1 ? 'concept/character' : 'concept/level-' + level);
export const assembledOf = level => 'model/' + (level === 1 ? '' : 'level-' + level + '-') + 'assembled';

// { kind: 'upgrade' | 'size', count, name, rule, steps } of a building with levels, or null.
// `standard` is content/art/building-standard.json.
export function levelsOf(standard, art) {
  if (art.kind !== 'building') return null;
  for (const kind of ['upgrade', 'size']) {
    const { buildings, ...rest } = standard?.levels?.[kind] ?? {};
    const count = buildings?.[art.unitId ?? art.unit];
    if (count > 1) return { kind, count, ...rest };
  }
  return null;
}

// The steps of one level, with its number in the slots.
export const levelSteps = (levels, level) => JSON.parse(JSON.stringify(levels.steps).replaceAll('{level}', level));

// "level 2", "levels 2, 3 and 4".
export function levelText(numbers) {
  if (numbers.length === 1) return 'level ' + numbers[0];
  return 'levels ' + numbers.slice(0, -1).join(', ') + ' and ' + numbers.at(-1);
}
