import { button, el, link } from '../dom.js';
import { standardUrl } from './unit-standard.js';

const labels = { done: 'Done', next: 'Next', redo: 'Redo', todo: 'To do' };

// The ten art steps of a unit as a checklist (T155). Only the next step can be
// marked, once what it needs exists, and only the last one done can be undone.
export function stepChecklist(progress, setStep) {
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
  return el('section', { class: 'panel', id: 'art-steps', 'aria-label': 'Art steps', tabindex: '-1' },
    el('h2', {}, 'Art steps · ' + progress.done + ' of ' + progress.total),
    el('p', { class: 'muted' }, 'In this order. The rules are in the ', link('Art flow', standardUrl), '.'),
    el('ol', { class: 'art-steps' }, progress.steps.map(item)), errorBox);
}
