import { api } from '../api.js';
import { heading } from '../components/page.js';
import { el, empty, link, main } from '../dom.js';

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
    el('section', { class: 'panel', 'aria-label': 'Art steps' }, el('h2', {}, 'Art steps'),
      el('ol', {}, report.steps.map(step => el('li', {}, el('strong', {}, step.name + ' (' + step.tool + '): '), step.rule)))),
    report.building ? el('section', { class: 'panel', 'aria-label': 'Building steps' }, el('h2', {}, 'Building steps'),
      el('p', {}, report.building.summary),
      el('ol', {}, report.building.steps.map(step => el('li', {}, el('strong', {}, step.name + ' (' + step.tool + '): '), step.rule)))) : null,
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
