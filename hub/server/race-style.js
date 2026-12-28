// The art style of a race (T159): content/art/<race>/style.json says how every
// unit of the race must look, and its approved unit concepts are the pictures
// to follow. References are found, not listed, so a new approval joins by itself.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { mediaUrl, raceArt } from './art.js';
import { styleOf, validStyles } from './building-styles.js';
import { validBodies } from './hero-bodies.js';

const filled = value => typeof value === 'string' && value.trim() !== '';
const lists = { body: ['name', 'value'], palette: ['name', 'hex', 'use'], rules: ['name', 'text'] };

export function validateRaceStyle(style, race) {
  if (!style || typeof style !== 'object') return ['style must be an object'];
  const errors = [];
  if (style.format !== 'warlords-race-style' || style.version !== 1) errors.push('format must be warlords-race-style version 1');
  if (style.race !== race) errors.push('race must be ' + race);
  for (const field of ['name', 'summary', 'basis']) if (!filled(style[field])) errors.push(field + ' is missing');
  for (const [list, fields] of Object.entries(lists)) {
    const valid = Array.isArray(style[list]) && style[list].every(entry => fields.every(field => filled(entry?.[field])) &&
      (list !== 'palette' || /^#[0-9A-Fa-f]{6}$/.test(entry.hex)));
    if (!valid) errors.push(list + ' must be a list of ' + fields.join(', '));
  }
  if (style.face !== undefined && !(Array.isArray(style.face) && style.face.length && style.face.every(entry => filled(entry?.name) && filled(entry.value)))) errors.push('face must be a list of name, value');
  // What a face or a body is taken from (T601): a file of this machine or a page.
  if (style.sources !== undefined && !(Array.isArray(style.sources) && style.sources.every(entry => filled(entry?.name) && filled(entry.take) &&
    (filled(entry.file) !== filled(entry.url)) && (!entry.url || /^https:\/\//.test(entry.url))))) errors.push('sources must be a list of name, take and one of file, url (https)');
  if (style.buildingStyles !== undefined && !validStyles(style.buildingStyles)) errors.push('buildingStyles must be a list of id, name, summary, each id once');
  else if (style.buildingStyles && style.gameStyle !== undefined && !style.buildingStyles.some(entry => entry.id === style.gameStyle)) errors.push('gameStyle must be the id of one of the buildingStyles');
  if (style.heroBodies !== undefined && !validBodies(style.heroBodies)) errors.push('heroBodies must be a list of id, name, summary, art and portraits, nothing twice');
  return errors;
}

// The race id must be checked by the caller.
export async function loadRaceStyle(content, race) {
  let style;
  try {
    style = JSON.parse(await readFile(join(content, 'art', race, 'style.json'), 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    if (error instanceof SyntaxError) throw Object.assign(new Error('Race style is not valid JSON.'), { status: 500 });
    throw error;
  }
  const errors = validateRaceStyle(style, race);
  if (errors.length) throw Object.assign(new Error('Invalid race style: ' + errors.join('; ')), { status: 500 });
  const references = (await raceArt(content, race)).flatMap(art => {
    if (art.kind === 'screen') return []; // the backgrounds of its panels (T551)
    const slot = art.slots['concept/character'];
    const version = slot?.versions.find(entry => entry.id === slot.approved);
    if (!version) return [];
    const own = style.buildingStyles?.find(entry => entry.id === styleOf(art, style.buildingStyles));
    return [{ unit: art.unit, name: art.name, ...(own ? { style: own.name } : {}), version: version.id,
      images: version.files.filter(file => file.kind === 'image').map(file => ({ name: file.name,
        url: mediaUrl(art, 'concept', 'character', version.id, file.name), hash: file.sha256,
        path: ['art', race, art.unit, 'concept/character', version.id, file.name].join('/') })) }];
  });
  return { style, references };
}
