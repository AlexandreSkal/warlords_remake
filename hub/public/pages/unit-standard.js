import { api } from '../api.js';
import { heading } from '../components/page.js';
import { button, el, empty, link, main } from '../dom.js';

function unitCard(unit, steps) {
  const name = id => steps.find(step => step.id === id)?.name ?? id;
  const redo = steps.find(step => unit.problems.some(problem => problem.step === step.id));
  return el('article', { class: 'panel' + (unit.problems.length ? ' standard-warning' : ''), 'aria-label': unit.name },
    el('h3', {}, unit.name),
    unit.problems.length ? [
      el('ul', {}, unit.problems.map(problem => el('li', {}, el('strong', {}, name(problem.step) + ': '), problem.text))),
      redo ? el('p', {}, 'Go back to: ' + redo.name + ' (' + redo.tool + ')') : null,
    ] : el('p', {}, 'Follows the standard.'),
    unit.art ? link('Unit art', '/production/art/' + unit.art) : null);
}

const span = gait => gait.clip + ' (' + gait.speed + ' cm/s): ' + (gait.from === null ? 'none' : gait.from + ' to ' + gait.to);

function movementTable(units) {
  const cell = (...content) => el('td', {}, ...content);
  return el('div', { class: 'table-wrap' }, el('table', {},
    el('thead', {}, el('tr', {}, ['Unit', 'Balance speed', 'Clip at that speed', 'Speeds each clip fits', 'Result'].map(label => el('th', { scope: 'col' }, label)))),
    el('tbody', {}, units.map(({ name, movement, problems }) => {
      const wrong = problems.filter(problem => ['animation', 'audit'].includes(problem.step) || problem.text.includes('balance speed'));
      return el('tr', {}, el('th', { scope: 'row' }, name),
        cell(movement ? movement.speed + ' (' + movement.needs + ' cm/s)' : '-'),
        cell(movement ? movement.clip + ', plays at ' + movement.rate + '×' : '-'),
        cell(movement ? movement.gaits.map(gait => el('div', {}, span(gait))) : '-'),
        cell(wrong.length ? wrong.map(problem => el('div', {}, problem.text)) : 'Fits'));
    }))));
}

// Reads balance and audit again, so a speed changed a moment ago counts (T189).
function movementCheck(rule) {
  const result = el('div', { 'aria-live': 'polite' });
  const check = button('Check animations', async () => {
    check.disabled = true;
    const report = await api('/api/unit-standard').catch(() => null);
    check.disabled = false;
    if (!report) return result.replaceChildren(empty('Could not check the animations.'));
    const units = report.units.filter(unit => unit.art);
    const bad = units.filter(unit => !unit.movement?.fits || unit.movement.gaits.length < report.movement.gaits).length;
    result.replaceChildren(
      el('p', {}, el('strong', {}, bad ? bad + ' of ' + units.length + ' units need new animations' : 'All ' + units.length + ' units fit')),
      movementTable(units));
  });
  return el('section', { class: 'panel', 'aria-label': 'Animation and speed' }, el('h2', {}, 'Animation and speed'),
    el('p', {}, rule.note), check, result);
}

export default async function render() {
  heading('Art flow', 'content/art/unit-standard.json');
  const report = await api('/api/unit-standard').catch(() => null);
  if (!report) {
    main.append(empty('Could not load the art flow.'));
    return;
  }
  const failing = report.units.filter(unit => unit.problems.length).length;
  const { limits } = report;
  main.append(
    el('p', {}, report.summary),
    el('section', { class: 'panel', 'aria-label': 'Units in the game' }, el('h2', {}, 'Units in the game'),
      report.audited ? [
        el('p', {}, el('strong', {}, failing + ' of ' + report.units.length + ' units are out of the standard'),
          ' · checked in Unreal on ' + new Date(report.audited).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' })),
        ...[...report.units].sort((a, b) => b.problems.length - a.problems.length).map(unit => unitCard(unit, report.steps)),
      ] : empty('No check was made in Unreal yet.')),
    report.movement ? movementCheck(report.movement) : null,
    el('section', { class: 'panel', 'aria-label': 'Art steps' }, el('h2', {}, 'Art steps'),
      el('ol', {}, report.steps.map(step => el('li', {}, el('strong', {}, step.name + ' (' + step.tool + '): '), step.rule))),
      report.converting ? el('p', {}, el('strong', {}, 'Units that convert buildings. '), report.converting.replaceAll('`', '')) : null),
    report.building ? el('section', { class: 'panel', 'aria-label': 'Building steps' }, el('h2', {}, 'Building steps'),
      el('p', {}, report.building.summary),
      el('ol', {}, report.building.steps.map(step => el('li', {}, el('strong', {}, step.name + ' (' + step.tool + '): '), step.rule))),
      report.building.levels ? [el('h3', {}, 'Buildings with levels'), el('p', {}, report.building.levels.summary.replace('{level}', 'The number in a slot')),
        ...['upgrade', 'size'].map(kind => report.building.levels[kind]).flatMap(group => [
          el('p', {}, el('strong', {}, group.name + '. '), group.rule),
          el('ol', {}, group.steps.map(step => el('li', {}, el('strong', {}, step.name + ' (' + step.tool + '): '), step.rule.replaceAll('{level}', 'N'))))])] : null) : null,
    el('section', { class: 'panel', 'aria-label': 'Limits' }, el('h2', {}, 'Limits per unit'),
      el('ul', {}, [
        'Up to ' + limits.triangles.toLocaleString('en-US') + ' triangles up close',
        limits.meshes + ' mesh and ' + limits.materials + ' material',
        'Textures up to ' + limits.colorTexture + ' pixels for colour and ' + limits.otherTexture + ' for normal and ORM',
        'Up to ' + limits.bones + ' bones, with root on top',
        'At least ' + limits.versions + ' versions by distance, the farthest with up to ' + limits.farVertices + ' vertices',
      ].map(text => el('li', {}, text))),
      el('p', { class: 'muted' }, report.limitsNote), el('p', {}, report.heroes)));
}
