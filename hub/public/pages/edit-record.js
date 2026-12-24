import { el, link, main } from '../dom.js';
import { editForm } from '../components/edit-form.js';
import { heading } from '../components/page.js';

const back = { 'balance/units': ['Balance', '/balance'], mechanics: ['the Mechanics map', '/game/mechanics'],
  attributes: ['the Mechanics map', '/game/mechanics?in=attributes'] };

export default function render({ folder, id }) {
  const path = folder + '/' + id + '.json';
  const [section, href] = back[folder];
  main.append(link('Back to ' + section, href));
  heading(id, path);
  main.append(editForm(path), el('p', {}, 'Saved edits stay uncommitted until an agent reviews them. See ',
    link('Pending changes', '/production/changes'), '.'));
}
