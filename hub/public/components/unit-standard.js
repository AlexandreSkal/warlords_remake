import { api } from '../api.js';
import { el, link } from '../dom.js';

export const standardUrl = '/production/unit-standard';

// A warning about units in the game that skipped a step of the standard, or
// null. With `art` ("race/unit") only that unit, with each problem.
export async function standardWarning(art = null) {
  const report = await api('/api/unit-standard').catch(() => null);
  const failing = report?.units.filter(unit => unit.problems.length && (!art || unit.art === art)) ?? [];
  if (!failing.length) return null;
  const text = art ? 'This unit is in the game out of the standard. '
    : failing.length + (failing.length === 1 ? ' unit in the game is' : ' units in the game are') + ' out of the standard. ';
  return el('section', { class: 'panel standard-warning', role: 'alert', 'aria-label': 'Units out of the standard' },
    el('p', {}, el('strong', {}, text), link('Unit standard', standardUrl)),
    art ? el('ul', {}, failing.flatMap(unit => unit.problems.map(problem => el('li', {}, problem.text)))) : null);
}
