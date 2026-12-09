import { api } from '../api.js';
import { link, list, empty, main } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';
import { modelUrl } from '../urls.js';

export default function render() {
  heading('Assets', 'content/');
  const race = new URLSearchParams(location.search).get('race');
  main.append(asyncPanel('Unit models', null, async () => {
    const { units } = await api('/api/content');
    const modeled = units.filter(unit => unit.model && (!race || unit.race === race));
    return modeled.length ? list(modeled.map(unit => link(unit.name, modelUrl(unit))))
      : empty('No unit models in content/races/. See T025 for the full asset library.');
  }, 'Could not load models.'));
}
