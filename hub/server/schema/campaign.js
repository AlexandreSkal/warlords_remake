// Checks content/world/etheria.json (T628), the provinces of the campaign map.
const format = 'warlords-campaign';
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const races = new Set(['Humans', 'Dwarves', 'Undead', 'Barbarians', 'Minotaurs', 'Orcs', 'High Elves', 'Wood Elves',
  'Dark Elves', 'Fey', 'Dark Dwarves', 'Daemons']);
export const campaignPath = 'world/etheria.json';

const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const list = value => Array.isArray(value) ? value : [];
const text = value => typeof value === 'string' && value.trim() !== '';
const texts = value => Array.isArray(value) && value.every(text);

// Returns a list of { field, message }; empty when the document is good.
export function validateCampaign(document) {
  const errors = [];
  const report = (field, message) => errors.push({ field, message });
  if (!isObject(document)) return [{ field: '', message: 'Expected an object' }];
  if (document.format !== format) report('format', 'Expected ' + format);
  if (document.version !== 1) report('version', 'Expected 1');
  if (!text(document.name)) report('name', 'Expected a name');
  if (!isObject(document.goals)) report('goals', 'Expected an object of goals');
  if (!Array.isArray(document.realms)) report('realms', 'Expected a list');
  if (!list(document.provinces).length) report('provinces', 'Expected a list with at least one province');
  const goals = isObject(document.goals) ? document.goals : {};
  const realms = new Set(list(document.realms).map(realm => realm?.id));
  const rows = list(document.provinces);
  const byId = new Map(rows.filter(isObject).map(row => [row.id, row]));
  const ids = new Set();
  const numbers = new Set();
  const capitals = new Map();

  rows.forEach((row, index) => {
    const at = 'provinces.' + index;
    if (!isObject(row)) return report(at, 'Expected an object');
    const fail = (field, message) => report(at + '.' + field, (text(row.name) ? row.name : row.id) + ': ' + message);
    if (!text(row.id) || !slug.test(row.id)) fail('id', 'expected a lowercase id');
    else if (ids.has(row.id)) fail('id', 'repeated id ' + row.id);
    ids.add(row.id);
    // 255 is "no province" in regions.png.
    if (!Number.isInteger(row.number) || row.number < 0 || row.number > 254) fail('number', 'expected 0 to 254');
    else if (numbers.has(row.number)) fail('number', 'repeated number ' + row.number);
    numbers.add(row.number);
    if (!text(row.name)) fail('name', 'expected a name');
    if (!realms.has(row.realm)) fail('realm', 'unknown realm ' + row.realm);
    if (!races.has(row.race)) fail('race', 'unknown race ' + row.race);
    if (row.owner !== null && !races.has(row.owner)) fail('owner', 'unknown race ' + row.owner);
    if (typeof row.capital !== 'boolean') fail('capital', 'expected true or false');
    if (row.capital === true) {
      if (!row.owner) fail('owner', 'a capital has an owner from the start');
      else if (capitals.has(row.owner)) fail('capital', 'the ' + row.owner + ' already have the capital ' + capitals.get(row.owner));
      else capitals.set(row.owner, row.id);
    }
    if (!Number.isInteger(row.tribute) || row.tribute < 0) fail('tribute', 'expected a number of crowns');
    if (row.bonus !== null && !(isObject(row.bonus) && Number.isInteger(row.bonus.type) && Number.isInteger(row.bonus.value) && text(row.bonus.text))) {
      fail('bonus', 'expected null or type, value and text');
    }
    if (!text(row.climate)) fail('climate', 'expected a climate');
    if (!Array.isArray(row.at) || row.at.length !== 2 || !row.at.every(part => part >= 0 && part <= 1)) fail('at', 'expected two numbers from 0 to 1');
    if (!isObject(row.stage)) fail('stage', 'expected an object');
    else {
      if (!text(row.stage.idea)) fail('stage.idea', 'expected the idea of the stage');
      if (!Object.hasOwn(goals, row.stage.goal)) fail('stage.goal', 'unknown goal ' + row.stage.goal);
      for (const key of ['rules', 'victory']) if (!texts(row.stage[key])) fail('stage.' + key, 'expected a list of texts');
    }
    for (const key of ['land', 'sea']) {
      if (!Array.isArray(row[key])) fail(key, 'expected a list of province ids');
      const seen = new Set();
      for (const other of list(row[key])) {
        if (other === row.id) fail(key, 'is a neighbour of itself');
        else if (seen.has(other)) fail(key, 'repeats ' + other);
        else if (!byId.has(other)) fail(key, 'unknown province ' + other);
        else if (!list(byId.get(other)[key]).includes(row.id)) fail(key, other + ' is not a neighbour of ' + row.id + ' by ' + key);
        seen.add(other);
      }
    }
  });
  errors.push(...unreached(rows, byId));
  return errors;
}

// Every province must be reachable from the first one, over land and sea.
function unreached(rows, byId) {
  const first = rows.find(isObject);
  if (!first) return [];
  const reached = new Set([first.id]);
  for (const id of reached) {
    const row = byId.get(id);
    for (const other of [...list(row?.land), ...list(row?.sea)]) if (byId.has(other)) reached.add(other);
  }
  return rows.flatMap((row, index) => isObject(row) && !reached.has(row.id)
    ? [{ field: 'provinces.' + index, message: row.name + ': cannot be reached from ' + first.name }] : []);
}
