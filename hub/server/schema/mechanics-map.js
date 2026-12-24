// Checks content/mechanics-map/ (T251); the format is in its README.
import { existsSync } from 'node:fs';
import { readdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { checkFields } from '../../public/editable.js';
import { certainties, decisions, origins, segments, unrealStates } from '../../public/mechanics-map.js';

const format = 'warlords-mechanics-map';
const optional = spec => ({ ...spec, optional: true });
const object = fields => ({ type: 'object', fields });
const oneOf = values => ({ type: 'enum', values });
const name = { type: 'string', max: 120 };
const text = { type: 'string', max: 4000 };
const slug = '[a-z0-9]+(?:-[a-z0-9]+)*';
const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);

export const mapPath = new RegExp('^mechanics-map/(' + slug + ')\\.json$');
const linkForm = new RegExp('^(' + slug + ')/' + slug + '$');
const valuesForm = new RegExp('^' + slug + '(?:/' + slug + ')+$');

const segmentFields = {
  segment: oneOf(segments), name, summary: text,
  mechanics: { type: 'list', max: 200, items: object({
    id: { type: 'id' }, name, group: optional(name),
    origin: oneOf(origins), decision: oneOf(decisions),
    wbc2: optional(object({ rule: text, source: text, certainty: oneOf(certainties) })),
    ours: optional(object({ rule: text, decided: name })),
    question: optional(object({ text, recommendation: text })),
    values: optional(name),
    links: optional({ type: 'list', max: 40, items: name }),
    firstPlayable: oneOf([true, false]),
    unreal: object({ state: oneOf(unrealStates), note: optional({ type: 'scalar', max: 4000 }) }),
  }) },
};

const mechanicsOf = document => Array.isArray(document?.mechanics) ? document.mechanics : [];

// Reads every segment file. A file that cannot be read gives an error, not a failure.
export async function readMechanicsMap(root) {
  const files = {};
  const errors = [];
  const names = await readdir(join(root, 'mechanics-map')).catch(() => []);
  for (const path of names.sort().map(entry => 'mechanics-map/' + entry).filter(path => mapPath.test(path))) {
    try {
      files[path] = JSON.parse((await readFile(join(root, path), 'utf8')).replace(/^\uFEFF/, ''));
    } catch (error) {
      errors.push({ path, message: error instanceof SyntaxError ? 'Invalid JSON' : 'Cannot read content file' });
    }
  }
  return { files, errors };
}

// What a decision needs beside the plain fields.
function checkDecision(mechanic, fail) {
  const { decision, origin } = mechanic;
  if (!isObject(mechanic.wbc2)) {
    if (origin === 'wbc2') fail('wbc2', 'Required when the origin is wbc2');
    else if (['same', 'changed', 'unused'].includes(decision)) fail('wbc2', 'Required when the decision is ' + decision);
  }
  if (['changed', 'own'].includes(decision) && !mechanic.ours) fail('ours', 'Required when the decision is ' + decision);
  if (decision === 'open' && !mechanic.question) fail('question', 'Required when the decision is open');
  if (decision !== 'open' && mechanic.question) fail('question', 'Only for the decision open');
}

// `files` maps content paths to documents; `root` is the content folder that
// `values` points into. Returns { errors, warnings }, each { path, message }.
export function validateMechanicsMap(files, root) {
  const errors = [];
  const warnings = [];
  const known = new Map(Object.entries(files).map(([path, document]) =>
    [mapPath.exec(path)[1], new Set(mechanicsOf(document).map(mechanic => mechanic?.id))]));
  for (const [path, document] of Object.entries(files)) {
    const file = mapPath.exec(path)[1];
    // Problems name the mechanic: nobody counts entries in a long file.
    const report = (list, field, message) => {
      const index = /^mechanics\.(\d+)/.exec(field)?.[1];
      const mechanic = index && document.mechanics[index];
      const who = mechanic && (mechanic.name || mechanic.id);
      list.push({ path: field ? path + '#' + field : path, message: (typeof who === 'string' ? who + ': ' : '') + message });
    };
    if (!isObject(document)) {
      report(errors, '', 'Expected an object');
      continue;
    }
    if (document.format !== format) {
      report(errors, 'format', 'Expected ' + format);
      continue;
    }
    if (document.version !== 1) {
      report(errors, 'version', `Unsupported version ${JSON.stringify(document.version) ?? 'missing'} of ${format}`);
      continue;
    }
    const { format: _format, version: _version, ...rest } = document;
    const shape = [];
    checkFields(segmentFields, rest, '', shape);
    for (const { field, message } of shape) report(errors, field, message);
    if (segments.includes(document.segment) && document.segment !== file) report(errors, 'segment', `Must match the file name (${file})`);
    const ids = new Set();
    mechanicsOf(document).forEach((mechanic, index) => {
      if (!isObject(mechanic)) return;
      const at = field => 'mechanics.' + index + '.' + field;
      const fail = (field, message) => report(errors, at(field), message);
      if (ids.has(mechanic.id)) fail('id', 'Repeated id ' + mechanic.id);
      if (mechanic.id) ids.add(mechanic.id);
      checkDecision(mechanic, fail);
      (Array.isArray(mechanic.links) ? mechanic.links : []).forEach((link, position) => {
        if (typeof link !== 'string') return;
        const field = 'links.' + position;
        const segment = linkForm.exec(link)?.[1];
        if (!segment) fail(field, 'Expected segment/id');
        else if (!segments.includes(segment)) fail(field, 'No segment ' + segment);
        else if (link === file + '/' + mechanic.id) fail(field, 'Links to itself');
        else if (!known.has(segment)) report(warnings, at(field), `The segment ${segment} is not written yet`);
        else if (!known.get(segment).has(link.slice(segment.length + 1))) fail(field, 'No mechanic ' + link);
      });
      const { values } = mechanic;
      if (typeof values === 'string' && !(valuesForm.test(values) &&
          (existsSync(join(root, values + '.json')) || existsSync(join(root, values))))) fail('values', 'No file ' + values);
    });
  }
  return { errors, warnings };
}
