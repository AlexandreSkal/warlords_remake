import { api } from '../api.js';
import { main, el, link, empty, cards } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { unitUrl, modelUrl } from '../urls.js';

export default async function renderModels({ race: page, unit: raceId }) {
  const data = await api('/api/content');
  if (!page) {
    heading('3D Models', 'content/races/');
    main.append(cards(data.races, race => '/models/' + race.id));
    return;
  }
  const race = data.races.find(item => item.id === page);
  if (!race) return missing();
  const units = data.units.filter(unit => unit.race === page);
  if (!raceId) {
    main.append(link('All model races', '/models'));
    heading(race.name + ' models', race.path, race.draft);
    main.append(units.length ? cards(units, modelUrl) : empty('No units yet.'));
    return;
  }
  const unit = units.find(item => item.id === raceId);
  if (!unit) return missing();
  main.append(el('div', { class: 'actions' }, link(race.name + ' models', '/models/' + race.id), link('Unit design', unitUrl(unit))));
  heading(unit.name + ' model', unit.path, unit.draft, 'model');
  if (!unit.model) {
    main.append(el('div', { id: 'model', class: 'model-empty' }, empty('No model yet.')));
    return;
  }
  const container = el('div', { id: 'model', class: 'viewer' });
  main.append(container);
  try {
    const { showModel } = await import('/viewer.js');
    await showModel(container, unit.path.startsWith('races/')
      ? unit.path.slice(0, -'unit.json'.length) + unit.model : unit.model);
  } catch (error) {
    container.replaceChildren(empty('Unable to show model. ' + error.message));
  }
}
