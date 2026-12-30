import { button, el, link } from '../dom.js';
import { standardUrl } from './unit-standard.js';

const labels = { done: 'Done', next: 'Next', redo: 'Redo', todo: 'To do' };

// The title of a large section, which opens and closes it.
export function sectionToggle(label, summary, { expanded, toggle, controls }) {
  return el('h2', {}, button([el('span', { 'aria-hidden': 'true' }, expanded ? '▾ ' : '▸ '), label, ' ', el('small', {}, summary)],
    toggle, { class: 'art-stage-toggle', 'aria-expanded': String(expanded), 'aria-controls': controls }));
}

// The ten art steps of a unit as a checklist (T155). Only the next step can be
// marked, once what it needs exists, and only the last one done can be undone.
// Closed, only the title with the count shows (T157).
export function stepChecklist(progress, { expanded, toggle, setStep }) {
  const errorBox = el('div');
  const last = progress.steps.filter(step => step.state === 'done').at(-1);
  const item = step => {
    const open = step.id === progress.next;
    const date = step.date ? ' · ' + new Date(step.date).toLocaleDateString('en-GB', { dateStyle: 'medium' }) + ' by ' + step.by : '';
    return el('li', { class: 'art-step art-step-' + step.state },
      el('div', { class: 'art-step-line' },
        el('span', { class: 'art-step-mark', 'aria-hidden': 'true' }, step.state === 'done' ? '✓' : ''),
        el('strong', {}, step.name), el('span', { class: 'muted' }, step.tool),
        el('span', { class: 'status-badge' }, labels[step.state] + date)),
      open || step.state === 'done' ? null : el('p', { class: 'muted' }, step.rule),
      open ? [
        el('p', {}, step.rule),
        step.state === 'redo' ? el('p', {}, 'The approved concept or the files changed after this was done.') : null,
        el('p', {}, step.missing.length ? 'Still needs: ' + step.missing.join('; ') : 'Everything it needs is here.'),
        button('Mark ' + step.name + ' as done', () => setStep(step.id, true, errorBox), step.missing.length ? { disabled: '' } : {}),
      ] : null,
      step === last ? button('Undo ' + step.name, () => setStep(step.id, false, errorBox), { class: 'quiet' }) : null);
  };
  return el('section', { class: 'panel art-stage', id: 'art-steps', 'data-stage': 'steps', 'aria-label': 'Art steps', tabindex: '-1' },
    sectionToggle('Art steps', progress.done + ' of ' + progress.total, { expanded, toggle, controls: 'art-steps-list' }),
    el('div', { id: 'art-steps-list', ...(expanded ? {} : { hidden: '' }) }, expanded ? [
      el('p', { class: 'muted' }, 'In this order. The rules are in the ', link('Art flow', standardUrl), '.'),
      progress.converting ? el('p', {}, el('strong', {}, 'Converts buildings. '), progress.converting.replaceAll('`', '')) : null,
      progress.reuse ? el('div', {}, el('p', {}, el('strong', {}, 'Reuse. '), link('What units share', '/production/shared-parts')),
        el('ul', {}, progress.reuse.map(line => el('li', {}, line.replaceAll('`', ''))))) : null,
      el('ol', { class: 'art-steps' }, progress.steps.map(item)), errorBox] : null));
}
