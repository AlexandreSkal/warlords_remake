import { api } from '../api.js';
import { cards, empty, main } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';
import { raceUrl } from '../urls.js';

export default function render() {
  heading('Races', 'content/races/');
  main.append(asyncPanel('Race directory', null, async () => {
    const { races } = await api('/api/content');
    return races.length ? cards(races, raceUrl) : empty('No race data in content/races/<race>/race.json. See T023 for roster balance views.');
  }, 'Could not load races.'));
}
