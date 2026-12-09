export const routes = [
  ['home', /^\/$/],
  ['design', /^\/design\/?$/],
  ['legacy-races', /^\/design\/races\/?$/],
  ['legacy-race', /^\/design\/races\/(?<race>[a-z0-9-]+)\/?$/],
  ['legacy-unit', /^\/design\/races\/(?<race>[a-z0-9-]+)\/(?<unit>[a-z0-9-]+)\/?$/],
  ['levels', /^\/levels(?:\/(?<world>[a-z0-9-]+))?\/?$/],
  ['models', /^\/models(?:\/(?<race>[a-z0-9-]+)(?:\/(?<unit>[a-z0-9-]+))?)?\/?$/],
  ['knowledge', /^\/knowledge(?:\/(?<article>[a-z0-9-]+))?\/?$/],
  ['legacy-tasks', /^\/tasks(?:\/(?<task>T\d+))?\/?$/],
  ['reference', /^\/reference(?:\/(?<dataset>[a-z0-9-]+)(?:\/(?<index>\d+))?)?\/?$/],
  ['reference-record', /^\/reference\/(?<dataset>[a-z0-9-]+)\/(?<key>[A-Za-z0-9-]+(?:\/[a-z0-9-]+)?)\/?$/],
  ['vision', /^\/design\/vision\/?$/],
  ['decisions', /^\/design\/decisions(?:\/(?<decision>[a-z0-9-]+))?\/?$/],
  ['races', /^\/races\/?$/],
  ['race', /^\/races\/(?<race>[a-z0-9-]+)\/?$/],
  ['unit', /^\/races\/(?<race>[a-z0-9-]+)\/units\/(?<unit>[a-z0-9-]+)\/?$/],
  ['building', /^\/races\/(?<race>[a-z0-9-]+)\/buildings\/(?<building>[a-z0-9-]+)\/?$/],
  ['tech-tree', /^\/races\/(?<race>[a-z0-9-]+)\/tech-tree\/?$/],
  ['race-hero', /^\/races\/(?<race>[a-z0-9-]+)\/hero\/?$/],
  ['heroes', /^\/heroes\/?$/],
  ['profession', /^\/heroes\/professions\/(?<profession>[a-z0-9-]+)\/?$/],
  ['hero-class', /^\/heroes\/classes\/(?<class>[a-z0-9-]+)\/?$/],
  ['ability', /^\/heroes\/abilities\/(?<ability>[a-z0-9-]+)\/?$/],
  ['skill', /^\/heroes\/skills\/(?<skill>[a-z0-9-]+)\/?$/],
  ['item', /^\/heroes\/items\/(?<item>[a-z0-9-]+)\/?$/],
  ['magic', /^\/magic\/?$/],
  ['school', /^\/magic\/(?<school>[a-z0-9-]+)\/?$/],
  ['spell', /^\/magic\/(?<school>[a-z0-9-]+)\/spells\/(?<spell>[a-z0-9-]+)\/?$/],
  ['campaign', /^\/world\/campaign\/?$/],
  ['neutral', /^\/world\/neutral(?:\/(?<kind>units|objects)(?:\/(?<entity>[a-z0-9-]+))?)?\/?$/],
  ['map', /^\/world(?:\/(?<world>(?!campaign\/|neutral\/)[a-z0-9-]+))?\/maps\/(?<map>[a-z0-9-]+)\/?$/],
  ['world', /^\/world(?:\/(?<world>(?!campaign(?:\/|$)|neutral(?:\/|$))[a-z0-9-]+))?\/?$/],
  ['systems', /^\/systems\/?$/],
  ['system', /^\/systems\/(?<system>economy|combat|progression)\/?$/],
  ['tasks', /^\/production\/tasks(?:\/(?<task>T\d+))?\/?$/],
  ['production', /^\/production\/?$/],
  ['feedback', /^\/production\/feedback\/?$/],
  ['playtests', /^\/production\/playtests(?:\/(?<playtest>[a-z0-9-]+))?\/?$/],
  ['assets', /^\/production\/assets\/?$/],
  ['guide', /^\/guide(?:\/(?<article>[a-z0-9-]+))?\/?$/],
];

export function matchRoute(pathname) {
  for (const [id, pattern] of routes) {
    const match = pattern.exec(pathname);
    if (match) return { id, params: { ...match.groups } };
  }
  return { id: 'missing', params: {} };
}
