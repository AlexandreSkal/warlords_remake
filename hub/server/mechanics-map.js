// What the Mechanics map page shows (T251). The files are read on every load.
import { decisions, segments, unrealStates } from '../public/mechanics-map.js';
import { mapPath, readMechanicsMap, validateMechanicsMap } from './schema/mechanics-map.js';

const isText = value => typeof value === 'string' && value.trim() !== '';

// Enough for a card. Anything else that is wrong is only listed as a problem.
const drawable = mechanic => isText(mechanic?.id) && isText(mechanic.name) &&
  decisions.includes(mechanic.decision) && unrealStates.includes(mechanic.unreal?.state);

export async function loadMechanicsMap(content) {
  const { files, errors } = await readMechanicsMap(content);
  const found = [];
  for (const id of segments) {
    const document = files['mechanics-map/' + id + '.json'];
    if (!Array.isArray(document?.mechanics)) continue;
    const seen = new Set();
    const mechanics = document.mechanics.filter(mechanic => drawable(mechanic) && !seen.has(mechanic.id) && seen.add(mechanic.id))
      .map(mechanic => ({ ...mechanic, links: Array.isArray(mechanic.links) ? mechanic.links.filter(isText) : [] }));
    found.push({ id, name: isText(document.name) ? document.name : id, summary: isText(document.summary) ? document.summary : '', mechanics });
  }
  const present = new Set([...Object.keys(files), ...errors.map(error => error.path)].map(path => mapPath.exec(path)[1]));
  return { segments: found, missing: segments.filter(id => !present.has(id)),
    problems: [...errors, ...validateMechanicsMap(files, content).errors] };
}
