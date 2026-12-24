import { el, link } from '../dom.js';
import { asyncPanel } from './panel.js';
import { artUrl, firstRun, loadArt, pictureAttrs, stages } from '../art-data.js';
import { runButton } from './runs.js';

// Summary of the art pipeline on the page of a unit (T129) or a building (T229).
// A building starts here with one press; `building` is its catalog or design record.
export function artPanel(race, unit, name = unit, building = null) {
  return asyncPanel('Art pipeline', null, async () => {
    const art = await loadArt(race, unit, name);
    if (!art) {
      if (building) {
        return el('div', {}, el('p', { class: 'empty' }, 'No art yet.'),
          runButton('Create three concepts', () => firstRun(race, 'buildings', building), run => location.assign(artUrl(run.race, run.unit))));
      }
      return el('div', {}, el('p', { class: 'empty' }, 'No art yet.'),
        link('Start the art pipeline', '/production/art?' + new URLSearchParams({ race, unit, name, unitId: unit })));
    }
    const slots = Object.entries(art.slots);
    const options = slots.map(([key]) => key).filter(key => key.startsWith('concept/option-'));
    const cover = ['concept/character', ...options, 'concept/body'].map(key => [key, art.slots[key]])
      .find(([, slot]) => slot?.approved);
    const coverVersion = cover && cover[1].versions.find(version => version.id === cover[1].approved);
    const coverFile = coverVersion?.files.find(file => file.kind === 'image');
    return el('div', { class: 'art-summary' },
      coverFile ? el('img', { class: 'art-cover', ...pictureAttrs(art, cover[0], coverVersion.id, coverFile.name, '5rem'), alt: art.name + ' approved concept' }) : null,
      el('ul', {}, stages.filter(([id]) => id !== 'rig' || art.kind !== 'building').map(([id]) => {
        const group = slots.filter(([key]) => key.startsWith(id + '/'));
        return el('li', {}, id + ' ' + group.filter(([, slot]) => slot.approved).length + '/' + group.length);
      })),
      link('Open the art pipeline', artUrl(art.race, art.unit)));
  }, 'Could not load the art pipeline.');
}
