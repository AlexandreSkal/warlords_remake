// Formats of the content files the Hub can edit. One file per item, each with
// `format` and `version`. Shared by the server, the browser form and the CLI,
// so it must not import Node or browser modules.

const id = { type: 'id' };
const name = { type: 'string', max: 120 };
const text = { type: 'string', max: 4000, multiline: true };
const amount = { type: 'number', min: 0 };
const optional = spec => ({ ...spec, optional: true });

export const mechanicStatuses = ['proposed', 'accepted', 'implemented', 'verified'];
export const damageTypes = ['piercing', 'crushing', 'slashing', 'fire', 'magic'];
export const viewRanges = ['very-short', 'short', 'average', 'long', 'very-long', 'extreme'];
export const mechanicCategories = ['combat', 'magic', 'economy', 'progression', 'movement', 'buildings', 'interface'];

export const editableKinds = {
  'balance-unit': {
    folder: 'balance/units', format: 'warlords-balance-unit', version: 1,
    fields: {
      id, name, race: id,
      reference: optional({ type: 'string', max: 16 }),
      races: optional({ type: 'list', max: 20, items: id }),
      tags: optional({ type: 'list', max: 20, items: id }),
      stats: { type: 'object', fields: {
        hits: amount, combat: amount, damage: amount, speed: amount,
        range: optional(amount), view: optional({ type: 'enum', values: viewRanges }), setupPoints: optional(amount),
        buildTime: optional(amount), armyPoints: optional(amount),
      } },
      // Of a hero: mechanics/hero-skills makes his skills and stats from them.
      attributes: optional({ type: 'object', fields: { str: amount, dex: amount, int: amount, cha: amount } }),
      damageType: { type: 'enum', values: damageTypes },
      armor: optional({ type: 'object', fields: Object.fromEntries(damageTypes.map(type => [type, optional(amount)])) }),
      cost: optional({ type: 'object', fields: {
        gold: optional(amount), metal: optional(amount), crystal: optional(amount), stone: optional(amount),
      } }),
      rules: optional({ type: 'list', max: 50, items: { type: 'object', fields: {
        mechanic: id,
        params: optional({ type: 'map', max: 20, values: { type: 'scalar', max: 200 } }),
        note: optional({ type: 'string', max: 300 }),
      } } }),
      notes: optional(text),
    },
  },
  mechanic: {
    folder: 'mechanics', format: 'warlords-mechanic', version: 1,
    fields: {
      id, name,
      status: { type: 'enum', values: mechanicStatuses },
      category: optional({ type: 'enum', values: mechanicCategories }),
      summary: text,
      parameters: optional({ type: 'list', max: 20, items: { type: 'object', fields: {
        id, type: { type: 'enum', values: ['number', 'integer', 'boolean', 'text', 'id'] },
        default: optional({ type: 'scalar', max: 200 }),
        description: optional(text),
      } } }),
      tables: optional({ type: 'list', max: 10, items: { type: 'table', fields: {
        id, name,
        columns: { type: 'list', max: 16, items: { type: 'string', max: 60 } },
        rows: { type: 'list', max: 200, items: { type: 'list', max: 16, items: { type: 'scalar', max: 60 } } },
      } } }),
      notes: optional(text),
    },
  },
  attribute: {
    folder: 'attributes', format: 'warlords-attribute', version: 1,
    fields: {
      id, name,
      kind: { type: 'enum', values: ['hero-skill', 'hero-stat', 'unit-stat', 'armor-type', 'damage-type'] },
      summary: text,
      formula: optional({ type: 'string', max: 60 }),
      affects: optional({ type: 'list', max: 20, items: name }),
      mechanics: optional({ type: 'list', max: 50, items: id }),
      notes: optional(text),
    },
  },
};

const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);

// Returns { kind, id } for content-relative paths the Hub may write, else null.
export function editablePath(path) {
  if (typeof path !== 'string') return null;
  for (const [kind, { folder }] of Object.entries(editableKinds)) {
    const prefix = folder + '/';
    if (!path.startsWith(prefix) || !path.endsWith('.json')) continue;
    const fileId = path.slice(prefix.length, -'.json'.length);
    if (fileId.length <= 64 && slug.test(fileId)) return { kind, id: fileId };
  }
  return null;
}

function check(spec, value, field, errors, draft) {
  const fail = message => errors.push({ field, message });
  switch (spec.type) {
    case 'id':
      if (typeof value !== 'string' || value.length > 64 || !slug.test(value)) fail('Expected a lowercase id');
      return;
    case 'string':
      if (typeof value !== 'string' || (!draft && !value.trim())) fail('Expected text');
      else if (value.length > spec.max) fail(`Use at most ${spec.max} characters`);
      return;
    case 'number':
      if (!Number.isFinite(value) || value < spec.min) fail(`Expected a number of at least ${spec.min}`);
      return;
    case 'enum':
      if (!spec.values.includes(value)) fail('Use one of ' + spec.values.join(', '));
      return;
    case 'scalar':
      if (!(Number.isFinite(value) || typeof value === 'boolean' ||
          (typeof value === 'string' && value.length <= spec.max))) fail('Expected a number, true/false or short text');
      return;
    case 'list':
      if (!Array.isArray(value)) return fail('Expected a list');
      if (value.length > spec.max) return fail(`Use at most ${spec.max} entries`);
      value.forEach((item, index) => check(spec.items, item, field + '.' + index, errors, draft));
      return;
    case 'map':
      if (!isObject(value)) return fail('Expected an object');
      if (Object.keys(value).length > spec.max) return fail(`Use at most ${spec.max} entries`);
      for (const [key, item] of Object.entries(value)) {
        if (!slug.test(key) || key.length > 64) errors.push({ field: field + '.' + key, message: 'Expected a lowercase id' });
        else check(spec.values, item, field + '.' + key, errors, draft);
      }
      return;
    case 'table':
      checkFields(spec.fields, value, field, errors, draft);
      if (Array.isArray(value?.columns) && Array.isArray(value?.rows)) {
        value.rows.forEach((row, index) => {
          if (Array.isArray(row) && row.length !== value.columns.length) {
            errors.push({ field: field + '.rows.' + index, message: `Expected ${value.columns.length} values, one per column` });
          }
        });
      }
      return;
    case 'object':
      checkFields(spec.fields, value, field, errors, draft);
  }
}

// Also checks the mechanics map (server/schema/mechanics-map.js), which the Hub does not edit.
export function checkFields(fields, value, prefix, errors, draft) {
  const at = key => prefix ? prefix + '.' + key : key;
  if (!isObject(value)) return errors.push({ field: prefix, message: 'Expected an object' });
  for (const [key, spec] of Object.entries(fields)) {
    if (!Object.hasOwn(value, key)) {
      if (!spec.optional && !draft) errors.push({ field: at(key), message: 'Required' });
    } else check(spec, value[key], at(key), errors, draft);
  }
  for (const key of Object.keys(value)) {
    if (!Object.hasOwn(fields, key)) errors.push({ field: at(key), message: 'Unknown field' });
  }
}

// Builds the catalog used to cross-check references: mechanic id -> the ids
// of its parameters. Takes the mechanic documents (invalid entries skipped).
export function mechanicCatalog(documents) {
  const mechanics = new Map();
  for (const document of documents) {
    if (!isObject(document) || typeof document.id !== 'string') continue;
    const parameters = Array.isArray(document.parameters) ? document.parameters : [];
    mechanics.set(document.id, parameters.map(parameter => parameter?.id).filter(value => typeof value === 'string'));
  }
  return { mechanics };
}

function checkReferences(kind, document, catalog, errors) {
  const known = catalog.mechanics;
  if (kind === 'balance-unit' && Array.isArray(document.rules)) {
    document.rules.forEach((rule, index) => {
      if (!isObject(rule) || typeof rule.mechanic !== 'string') return;
      const at = 'rules.' + index;
      if (!known.has(rule.mechanic)) return errors.push({ field: at + '.mechanic', message: 'Unknown mechanic ' + rule.mechanic });
      if (!isObject(rule.params)) return;
      for (const key of Object.keys(rule.params)) {
        if (!known.get(rule.mechanic).includes(key)) {
          errors.push({ field: at + '.params.' + key, message: `${rule.mechanic} has no parameter ${key}` });
        }
      }
    });
  }
  if (kind === 'attribute' && Array.isArray(document.mechanics)) {
    document.mechanics.forEach((mechanic, index) => {
      if (typeof mechanic === 'string' && !known.has(mechanic)) {
        errors.push({ field: 'mechanics.' + index, message: 'Unknown mechanic ' + mechanic });
      }
    });
  }
}

// Returns a list of { field, message }; empty when the file is valid. With
// `draft`, missing required fields are allowed so a form can check while typing.
// With `catalog` (from mechanicCatalog), rule and attribute references to
// mechanics must exist, and rule parameters must be declared by the mechanic.
export function validateEditable(path, document, { draft = false, catalog = null } = {}) {
  const target = editablePath(path);
  if (!target) return [{ field: '', message: 'This path cannot be edited from the Hub' }];
  if (!isObject(document)) return [{ field: '', message: 'Expected an object' }];
  const { format, version, fields } = editableKinds[target.kind];
  if (document.format !== format) return [{ field: 'format', message: 'Expected ' + format }];
  if (document.version !== version) {
    return [{ field: 'version', message: `Unsupported version ${JSON.stringify(document.version) ?? 'missing'} of ${format}` }];
  }
  const errors = [];
  const { format: _format, version: _version, ...rest } = document;
  checkFields(fields, rest, '', errors, draft);
  if (Object.hasOwn(document, 'id') && document.id !== target.id &&
      !errors.some(error => error.field === 'id')) {
    errors.push({ field: 'id', message: `Must match the file name (${target.id})` });
  }
  if (catalog) checkReferences(target.kind, document, catalog, errors);
  return errors;
}
