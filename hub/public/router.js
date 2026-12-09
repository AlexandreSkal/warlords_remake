const routes = [
  ['home', /^\/$/],
  ['design', /^\/design\/?$/],
  ['legacy-races', /^\/design\/races\/?$/],
  ['legacy-race', /^\/design\/races\/([a-z0-9-]+)\/?$/],
  ['legacy-unit', /^\/design\/races\/([a-z0-9-]+)\/([a-z0-9-]+)\/?$/],
  ['levels', /^\/levels(?:\/([a-z0-9-]+))?\/?$/],
  ['models', /^\/models(?:\/([a-z0-9-]+)(?:\/([a-z0-9-]+))?)?\/?$/],
  ['knowledge', /^\/knowledge(?:\/([a-z0-9-]+))?\/?$/],
  ['legacy-tasks', /^\/tasks(?:\/[^/]+)?\/?$/],
  ['reference', /^\/reference(?:\/([a-z0-9-]+)(?:\/(\d+))?)?\/?$/],
  ['reference-record', /^\/reference\/([a-z0-9-]+)\/([A-Za-z0-9-]+(?:\/[a-z0-9-]+)?)\/?$/],
  ['vision', /^\/design\/vision\/?$/],
  ['decisions', /^\/design\/decisions(?:\/([a-z0-9-]+))?\/?$/],
  ['races', /^\/races\/?$/],
  ['race', /^\/races\/([a-z0-9-]+)\/?$/],
  ['unit', /^\/races\/([a-z0-9-]+)\/units\/([a-z0-9-]+)\/?$/],
  ['building', /^\/races\/([a-z0-9-]+)\/buildings\/([a-z0-9-]+)\/?$/],
  ['tech-tree', /^\/races\/([a-z0-9-]+)\/tech-tree\/?$/],
  ['race-hero', /^\/races\/([a-z0-9-]+)\/hero\/?$/],
  ['heroes', /^\/heroes\/?$/],
  ['profession', /^\/heroes\/professions\/([a-z0-9-]+)\/?$/],
  ['hero-class', /^\/heroes\/classes\/([a-z0-9-]+)\/?$/],
  ['ability', /^\/heroes\/abilities\/([a-z0-9-]+)\/?$/],
  ['skill', /^\/heroes\/skills\/([a-z0-9-]+)\/?$/],
  ['item', /^\/heroes\/items\/([a-z0-9-]+)\/?$/],
  ['magic', /^\/magic\/?$/],
  ['school', /^\/magic\/([a-z0-9-]+)\/?$/],
  ['spell', /^\/magic\/([a-z0-9-]+)\/spells\/([a-z0-9-]+)\/?$/],
  ['campaign', /^\/world\/campaign\/?$/],
  ['neutral', /^\/world\/neutral(?:\/(units|objects)(?:\/([a-z0-9-]+))?)?\/?$/],
  ['map', /^\/world(?:\/(?!campaign\/|neutral\/)[a-z0-9-]+)?\/maps\/([a-z0-9-]+)\/?$/],
  ['world', /^\/world(?:\/((?!campaign(?:\/|$)|neutral(?:\/|$))[a-z0-9-]+))?\/?$/],
  ['systems', /^\/systems\/?$/],
  ['system', /^\/systems\/(economy|combat|progression)\/?$/],
  ['tasks', /^\/production\/tasks(?:\/(T\d+))?\/?$/],
  ['production', /^\/production\/?$/],
  ['feedback', /^\/production\/feedback\/?$/],
  ['playtests', /^\/production\/playtests(?:\/([a-z0-9-]+))?\/?$/],
  ['assets', /^\/production\/assets\/?$/],
  ['guide', /^\/guide(?:\/([a-z0-9-]+))?\/?$/],
];

export function matchRoute(pathname) {
  for (const [id, pattern] of routes) {
    const match = pattern.exec(pathname);
    if (match) return { id, params: match.slice(1).filter(value => value !== undefined) };
  }
  return { id: 'missing', params: [] };
}
