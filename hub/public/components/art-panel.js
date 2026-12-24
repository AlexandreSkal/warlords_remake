import { el, link } from '../dom.js';
import { asyncPanel } from './panel.js';
import { artUrl, loadArt, pictureAttrs, stages } from '../art-data.js';

// Unit page summary of the art pipeline (T129).
export function artPanel(race, unit, name = unit) {
  return asyncPanel('Art pipeline', null, async () => {
    const art = await loadArt(race, unit, name);
    if (!art) {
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
      el('ul', {}, stages.map(([id]) => {
        const group = slots.filter(([key]) => key.startsWith(id + '/'));
        return el('li', {}, id + ' ' + group.filter(([, slot]) => slot.approved).length + '/' + group.length);
      })),
      link('Open the art pipeline', artUrl(art.race, art.unit)));
  }, 'Could not load the art pipeline.');
}
