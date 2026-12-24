import { button, el, link, list } from '../dom.js';
import { idName, mediaUrl, refName } from '../art-data.js';
import { versionName } from '../art-compare.js';
import { describe, summarise } from '../art-text.js';

const folded = (title, ...content) => el('details', {}, el('summary', {}, title), ...content);
const section = (title, ...content) => el('section', {}, el('h3', {}, title), ...content);

function openDetails(art, key, slot, version) {
  const name = key + ' ' + versionName(version);
  const { about, inspiration, check, made, prompt, technical } = describe(version);
  const origins = [...inspiration, ...(version.basedOn ? ['Earlier version ' + idName(art, key, version.basedOn)] : []),
    ...(version.sources ?? []).map(source => 'Made from ' + refName(art, source))];
  const dialog = el('dialog', { class: 'art-details', 'aria-label': 'Details of ' + name },
    el('div', { class: 'section-heading' }, el('h2', {}, name), button('Close', () => dialog.close(), { class: 'quiet' })),
    about ? section('About', el('p', {}, about)) : null,
    origins.length ? section('Inspiration and origin', list(origins)) : null,
    check ? section(check.title, check.reason ? el('p', {}, check.reason) : null) : null,
    slot.requests.length ? section('Requests', list(slot.requests.map(entry =>
      entry.note + ' · ' + (entry.closedBy ? 'done in ' + idName(art, key, entry.closedBy) : 'open')))) : null,
    section('Files', list(version.files.map(file => link(file.name, mediaUrl(art, key, version.id, file.name))))),
    section('How it was made',
      el('p', {}, [...made, version.author, new Date(version.created).toLocaleString()].filter(Boolean).join(' · ')),
      prompt ? folded('Prompt', el('p', { class: 'art-prompt' }, prompt)) : null,
      version.code ? el('p', { class: 'muted' }, 'Folder: ' + key + '/' + version.id) : null,
      technical.length ? folded('Technical data', el('dl', {}, technical.flatMap(([term, value]) =>
        [el('dt', {}, term), el('dd', {}, value)]))) : null));
  dialog.addEventListener('close', () => dialog.remove());
  // A click on the backdrop closes it too.
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  document.body.append(dialog);
  dialog.showModal();
}

export const detailsButton = (art, key, slot, version) =>
  button('Details', () => openDetails(art, key, slot, version), { class: 'quiet' });

// The short line under a picture, and what the owner already asked to change.
export function versionSummary(version) {
  const text = summarise(version.note);
  return text ? el('p', { class: 'art-summary-line' }, text) : null;
}

export function openRequests(key, slot) {
  const waiting = slot.requests.filter(entry => !entry.closedBy);
  return waiting.length ? el('ul', { class: 'art-requests', 'aria-label': 'Open requests for ' + key },
    waiting.map(entry => el('li', {}, 'Requested: ' + entry.note))) : null;
}
