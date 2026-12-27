// The music of the game (T556): each piece of ours beside the one WBC2 plays at that moment.
import { api } from '../api.js';
import { el, main } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { heading } from '../components/page.js';

const path = 'music/pieces.json';

// One at a time, or two pieces sound together.
const alone = event => main.querySelectorAll('audio').forEach(other => other !== event.target && other.pause());

function sound(label, src, piece) {
  if (!src) return el('p', { class: 'muted' }, label + ': not on this computer.');
  const player = el('audio', { src, controls: '', preload: 'none', 'aria-label': label + ', ' + piece });
  player.addEventListener('play', alone);
  return el('figure', {}, el('figcaption', { class: 'muted' }, label), player);
}

export default async function render() {
  const { summary, pieces } = await api('/api/music');
  heading('Music', path);
  main.append(el('p', {}, summary), ...pieces.map(({ id, name, plays, caption, ours, wbc2 }) =>
    el('section', { class: 'panel effect', id: 'pieces.' + id, 'aria-labelledby': 'piece-' + id },
      el('div', { class: 'section-heading' }, el('h2', { id: 'piece-' + id }, name), commentButton(path, 'pieces.' + id, name)),
      el('p', {}, plays), sound('Ours', ours, name), sound('WBC2', wbc2, name),
      el('p', { class: 'muted' }, 'Asked for: ' + caption))));
}
