import { raceUrl, unitUrl } from './urls.js';

function redirectModels({ race, unit }, search) {
  if (unit) return unitUrl({ race, id: unit }) + search + '#model';
  const query = new URLSearchParams(search);
  if (race) query.set('race', race);
  return '/production/assets' + (query.size ? '?' + query : '');
}

// The Mechanics map took the place of the old Mechanics and Attributes lists (T261).
const mapSegments = { combat: 'combat', economy: 'economy', progression: 'heroes' };
const redirectToMap = ({ system }) => '/game/mechanics' + (system ? '?in=' + mapSegments[system] : '');

export const routes = [
  ['home', /^\/$/],
  ['design', /^\/design\/?$/, (_, search) => '/design/vision' + search],
  ['legacy-races', /^\/design\/races\/?$/, (_, search) => '/races' + search],
  ['legacy-race', /^\/design\/races\/(?<race>[a-z0-9-]+)\/?$/,
    ({ race }, search) => raceUrl({ id: race }) + search],
  ['legacy-unit', /^\/design\/races\/(?<race>[a-z0-9-]+)\/(?<unit>[a-z0-9-]+)\/?$/,
    ({ race, unit }, search) => unitUrl({ race, id: unit }) + search],
  ['levels', /^\/levels(?:\/(?<world>[a-z0-9-]+))?\/?$/,
    ({ world }, search) => '/world' + (world ? '/' + world : '') + search],
  ['models', /^\/models(?:\/(?<race>[a-z0-9-]+)(?:\/(?<unit>[a-z0-9-]+))?)?\/?$/, redirectModels],
  ['knowledge', /^\/knowledge(?:\/(?<article>[a-z0-9-]+))?\/?$/,
    ({ article }, search) => '/guide' + (article ? '/' + article : '') + search],
  ['legacy-tasks', /^\/tasks(?:\/(?<task>T\d+))?\/?$/,
    ({ task }, search) => '/production/tasks' + (task ? '/' + task : '') + search],
  ['reference-aoe2-ui', /^\/reference\/aoe2\/ui\/?$/],
  ['reference-aoe2', /^\/reference\/aoe2(?:\/(?<section>units|buildings|techs|civs)(?:\/(?<id>[a-z0-9-]+))?)?\/?$/],
  ['reference-ui', /^\/reference\/ui\/?$/],
  ['reference', /^\/reference(?:\/(?<dataset>[a-z0-9-]+)(?:\/(?<index>\d+))?)?\/?$/],
  ['reference-record', /^\/reference\/(?<dataset>[a-z0-9-]+)\/(?<key>[A-Za-z0-9-]+(?:\/[a-z0-9-]+)?)\/?$/],
  ['vision', /^\/design\/vision\/?$/],
  ['decisions', /^\/design\/decisions(?:\/(?<decision>[a-z0-9-]+))?\/?$/],
  ['mechanics-map', /^\/game\/mechanics\/?$/],
  ['effects', /^\/game\/effects\/?$/],
  ['game-ui', /^\/game\/ui\/?$/],
  ['game-ui-layout', /^\/game\/ui\/layout\/?$/],
  ['race', /^\/races\/(?<race>[a-z0-9-]+)\/(?<category>units|buildings)\/?$/],
  ['races', /^\/races\/?$/],
  ['race', /^\/races\/(?<race>[a-z0-9-]+)\/?$/],
  ['unit', /^\/races\/(?<race>[a-z0-9-]+)\/units\/(?<unit>[a-z0-9-]+)\/?$/],
  ['building', /^\/races\/(?<race>[a-z0-9-]+)\/buildings\/(?<building>[a-z0-9-]+)\/?$/],
  ['tech-tree', /^\/races\/(?<race>[a-z0-9-]+)\/tech-tree\/?$/],
  ['race-reference', /^\/races\/(?<race>[a-z0-9-]+)\/reference\/?$/],
  ['race-hero', /^\/races\/(?<race>[a-z0-9-]+)\/hero\/?$/],
  ['heroes', /^\/heroes\/?$/],
  ['profession', /^\/heroes\/professions\/(?<profession>[a-z0-9-]+)\/?$/],
  ['hero-class', /^\/heroes\/classes\/(?<class>[a-z0-9-]+)\/?$/],
  ['ability', /^\/heroes\/abilities\/(?<ability>[a-z0-9-]+)\/?$/],
  ['skill', /^\/heroes\/skills\/(?<skill>[a-z0-9-]+)\/?$/],
  ['items', /^\/heroes\/items\/?$/],
  ['item', /^\/heroes\/items\/(?<item>[a-z0-9-]+)\/?$/],
  ['magic', /^\/magic\/?$/],
  ['school', /^\/magic\/(?<school>[a-z0-9-]+)\/?$/],
  ['spell', /^\/magic\/(?<school>[a-z0-9-]+)\/spells\/(?<spell>[a-z0-9-]+)\/?$/],
  ['campaign', /^\/world\/campaign\/?$/],
  ['etheria', /^\/world\/etheria\/?$/],
  ['provinces', /^\/world\/provinces\/?$/],
  ['neutral', /^\/world\/neutral(?:\/(?<kind>units|objects)(?:\/(?<entity>[a-z0-9-]+))?)?\/?$/],
  ['map', /^\/world(?:\/(?<world>(?!campaign\/|neutral\/|etheria\/|provinces\/)[a-z0-9-]+))?\/maps\/(?<map>[a-z0-9-]+)\/?$/],
  ['world', /^\/world(?:\/(?<world>(?!campaign(?:\/|$)|neutral(?:\/|$)|etheria(?:\/|$)|provinces(?:\/|$))[a-z0-9-]+))?\/?$/],
  ['legacy-systems', /^\/(?:systems|mechanics)(?:\/(?<system>economy|combat|progression))?\/?$/, redirectToMap],
  ['mechanic-entry', /^\/mechanics\/(?<mechanic>[a-z0-9]+(?:-[a-z0-9]+)*)\/?$/],
  ['balance', /^\/balance\/?$/],
  ['legacy-attributes', /^\/attributes\/?$/, () => '/game/mechanics?in=attributes'],
  ['attribute', /^\/attributes\/(?<attribute>[a-z0-9]+(?:-[a-z0-9]+)*)\/?$/],
  ['tasks', /^\/production\/tasks(?:\/(?<task>T\d+))?\/?$/],
  ['production', /^\/production\/?$/, (_, search) => '/production/tasks' + search],
  ['feedback', /^\/production\/feedback\/?$/],
  ['playtests', /^\/production\/playtests(?:\/(?<playtest>[a-z0-9-]+))?\/?$/],
  ['matches', /^\/production\/matches(?:\/(?<match>[A-Za-z0-9-]+))?\/?$/],
  ['assets', /^\/production\/assets\/?$/],
  ['flow', /^\/production\/flow\/?$/],
  ['art', /^\/production\/art\/?$/],
  ['art-compare', /^\/production\/art\/compare\/?$/],
  ['art-unit', /^\/production\/art\/(?<race>[a-z0-9-]+)\/(?<unit>[a-z0-9-]+)\/?$/],
  ['motion', /^\/production\/art\/(?<race>[a-z0-9-]+)\/(?<unit>[a-z0-9-]+)\/motion\/?$/],
  ['art-tree', /^\/production\/art\/(?<race>[a-z0-9-]+)\/(?<unit>[a-z0-9-]+)\/tree\/?$/],
  ['upgrades', /^\/production\/upgrades\/?$/],
  ['shared-parts', /^\/production\/shared-parts\/?$/],
  ['unit-standard', /^\/production\/unit-standard\/?$/],
  ['pending-changes', /^\/production\/changes\/?$/],
  ['edit-record', /^\/edit\/(?<folder>balance\/units|mechanics|attributes)\/(?<id>[a-z0-9]+(?:-[a-z0-9]+)*)\/?$/],
  ['guide', /^\/guide(?:\/(?<article>[a-z0-9-]+))?\/?$/],
];

export function matchRoute(pathname) {
  for (const [id, pattern] of routes) {
    const match = pattern.exec(pathname);
    if (match) return { id, params: { ...match.groups } };
  }
  return { id: 'missing', params: {} };
}
