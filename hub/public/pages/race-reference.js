// The reference of a race (T602): where its look comes from, who the people are and the base
// prompt of every concept and portrait. The owner edits, approves and adds pictures here.
import { api } from '../api.js';
import { button, el, empty, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';

const proofTitle = proof => proof.name + (proof.old ? ' (older prompt)' : '');

function picture(race, entry, title = entry.name, more = []) {
  const url = '/api/race-reference/' + race + '/images/' + entry.id;
  const image = el('img', { src: url, alt: entry.name, loading: 'lazy' });
  image.addEventListener('error', () => image.replaceWith(el('span', { class: 'muted' }, 'Not on this machine')), { once: true });
  return el('li', {}, el('a', { href: url }, image), el('strong', {}, title), ...more);
}

export default async function render({ race }) {
  const { races } = await api('/api/navigation');
  const record = races.find(item => item.id === race);
  if (!record) return missing('Races', '/races');
  const url = '/api/race-reference/' + race;
  heading(record.name + ': reference');
  main.append(el('p', { class: 'muted' }, 'Where the look of this race comes from. Every concept and portrait starts with the base prompt, once you approve it. ', link('The race', '/races/' + race)));
  const body = el('div', { class: 'race-reference' });
  main.append(body);
  const status = el('p', { role: 'status' });
  const attempt = async (work, done) => {
    status.textContent = '';
    try { draw(await work()); status.textContent = done; } catch (error) { status.textContent = error.message; }
  };

  function editor(state) {
    const background = el('textarea', { id: 'reference-background', rows: '8', maxlength: '6000' });
    const prompt = el('textarea', { id: 'reference-prompt', rows: '18', maxlength: '6000' });
    background.value = state.board.background;
    prompt.value = state.board.prompt;
    return el('form', { submit: event => {
      event.preventDefault();
      attempt(() => api(url + '/text', { background: background.value, prompt: prompt.value, hash: state.hash }), 'Saved.');
    } }, el('label', { for: 'reference-background' }, 'Who they are'), background,
    el('label', { for: 'reference-prompt' }, 'Base prompt'), prompt,
    el('div', { class: 'reference-actions' }, el('button', { type: 'submit' }, 'Save'), button('Cancel', () => draw(state))));
  }

  function texts(state) {
    const { board, approved } = state;
    const section = el('section', { class: 'panel', 'aria-label': 'Base prompt' });
    section.append(el('h2', {}, 'Who they are'),
      ...(board.background ? board.background.split(/\n{2,}/).map(text => el('p', {}, text)) : [empty('Not written yet.')]),
      el('h2', {}, 'Base prompt ', board.prompt ? el('span', { class: 'status-badge' + (approved ? ' status-verified' : ' status-accepted') }, approved ? 'Approved ' + board.approved.date + (board.approved.by ? ' by the reviewer' : '') : 'Waits for you') : null),
      board.prompt ? el('pre', { class: 'reference-prompt' }, board.prompt) : empty('Not written yet. Nothing is drawn for this race without it.'),
      el('div', { class: 'reference-actions' },
        board.prompt && !approved ? button('Approve the prompt', () => attempt(() => api(url + '/approve', { hash: state.hash }), 'Approved.')) : null,
        button('Edit', () => section.replaceChildren(editor(state)))));
    return section;
  }

  function addForm() {
    const field = (name, label, attrs = {}) => {
      const input = el('input', { id: 'reference-' + name, name, ...attrs });
      return [el('label', { for: 'reference-' + name }, label), input];
    };
    return el('details', { class: 'panel' }, el('summary', {}, 'Add a picture'), el('form', { class: 'reference-add', submit: event => {
      event.preventDefault();
      const data = new FormData(event.target);
      const file = data.get('file');
      const query = new URLSearchParams(['name', 'group', 'take', 'url'].map(name => [name, data.get(name)]));
      attempt(async () => {
        const response = await fetch(url + '/images?' + query, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: file });
        const answer = await response.json();
        if (!response.ok) throw new Error(answer.error);
        return answer;
      }, 'Picture added.');
    } }, ...field('file', 'Picture (PNG, JPEG or WebP)', { type: 'file', accept: 'image/png,image/jpeg,image/webp', required: '' }),
    ...field('group', 'Game, film or source', { required: '', maxlength: '40' }), ...field('name', 'Name', { required: '', maxlength: '80' }),
    ...field('take', 'What to take from it', { maxlength: '300' }), ...field('url', 'Page it comes from (optional)', { type: 'url' }),
    el('button', { type: 'submit' }, 'Add')));
  }

  function draw(state) {
    const { board } = state;
    const groups = Map.groupBy(board.images, entry => entry.group);
    body.replaceChildren(texts(state), status,
      ...(board.proofs.length ? [el('section', { class: 'panel', 'aria-label': 'Proofs' }, el('h2', {}, 'What the prompt gives'),
        el('p', { class: 'muted' }, 'Drawn from the text and the board alone, to judge the prompt. They are not art of the game.'),
        el('ul', { class: 'reference-pictures reference-proofs' }, board.proofs.map(proof => picture(race, proof, proofTitle(proof)))))] : []),
      ...[...groups].map(([group, entries]) => el('section', { class: 'panel', 'aria-label': group }, el('h2', {}, group),
        el('ul', { class: 'reference-pictures' }, entries.map(entry => picture(race, entry, entry.name,
          [entry.take ? el('span', {}, entry.take) : null, entry.url ? el('a', { href: entry.url, rel: 'noreferrer' }, 'Source') : null]))))),
      ...(board.images.length ? [] : [empty('No pictures yet.')]),
      ...(board.links.length ? [el('section', { class: 'panel', 'aria-label': 'Pages' }, el('h2', {}, 'Pages'),
        el('ul', {}, board.links.map(entry => el('li', {}, el('a', { href: entry.url, rel: 'noreferrer' }, entry.name), ': ' + entry.take))))] : []),
      addForm());
  }
  try { draw(await api(url)); } catch (error) { body.append(el('p', { role: 'alert' }, error.message)); }
}
