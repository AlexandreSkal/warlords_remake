import { el, link } from '../dom.js';
import { asyncPanel } from './panel.js';
import { artUrl, firstRun, loadArt, pictureAttrs, stages } from '../art-data.js';
import { runButton } from './runs.js';
import { stylePicker, stylesOf } from './style-picker.js';
import { chosenStyle } from '../building-styles.js';

// Summary of the art pipeline on the page of a unit (T129) or a building (T229).
// A building starts here with one press; `building` is its catalog or design record.
export function artPanel(race, unit, name = unit, building = null, style = null) {
  return asyncPanel('Art pipeline', null, async () => {
    const art = await loadArt(race, unit, name, style?.id);
    if (!art) {
      if (building) {
        return el('div', {}, el('p', { class: 'empty' }, style ? 'No art in the style ' + style.name + ' yet.' : 'No art yet.'),
          runButton('Create three concepts', () => firstRun(race, 'buildings', building, style?.id), run => location.assign(artUrl(run.race, run.unit))));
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
      el('ul', {}, stages.filter(([id]) => id !== (art.kind === 'building' ? 'rig' : 'upgrade')).map(([id]) => {
        const group = slots.filter(([key]) => key.startsWith(id + '/'));
        return el('li', {}, id + ' ' + group.filter(([, slot]) => slot.approved).length + '/' + group.length);
      })),
      link('Open the art pipeline', artUrl(art.race, art.unit)));
  }, 'Could not load the art pipeline.');
}

// The art of a building in the chosen style (T369): the dropdown for the top of the
// page, null for a race without styles, and the panel that follows it.
export async function buildingArt(race, id, name, record) {
  const { style: found, styles } = await stylesOf(race, id, name).catch(() => ({ style: null, styles: [] }));
  const known = value => styles.find(style => style.id === value);
  const style = known(chosenStyle()) ?? known(found) ?? styles[0] ?? null;
  const panel = el('div', {}, artPanel(race, id, name, record, style));
  const picker = style && stylePicker(styles, style.id, value => panel.replaceChildren(artPanel(race, id, name, record, known(value))));
  return { picker, panel };
}
