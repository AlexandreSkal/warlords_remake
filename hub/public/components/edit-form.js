// Minimal generic form for the editable content files (balance units,
// mechanics, attributes). It follows the shared format in editable.js, checks
// a draft while typing and saves with the sha256 it read. A failed save keeps
// the draft in the form.
import { el, empty, link } from '../dom.js';
import { editableKinds, editablePath, validateEditable } from '../editable.js';

const label = key => key.replace(/([A-Z])/g, ' $1').replace(/^./, letter => letter.toUpperCase());

function setAt(document, parts, value) {
  let node = document;
  for (const part of parts.slice(0, -1)) {
    if (node[part] === undefined) node[part] = {};
    node = node[part];
  }
  const last = parts.at(-1);
  if (value === undefined) delete node[last];
  else node[last] = value;
}

function readControl(control) {
  const { kind } = control.dataset;
  if (kind === 'boolean') return control.checked;
  const raw = control.value;
  if (raw.trim() === '') return control.dataset.optional ? undefined : kind === 'string' ? raw : undefined;
  if (kind === 'number') return Number(raw);
  return raw;
}

function control(spec, value, parts, idPrefix) {
  const field = parts.join('.');
  const id = idPrefix + parts.join('-');
  const attrs = { id, name: field, 'data-field': field, 'aria-describedby': id + '-error' };
  if (spec.optional) attrs['data-optional'] = 'true';
  let input;
  if (spec.type === 'enum') {
    input = el('select', { ...attrs, 'data-kind': 'enum' },
      spec.optional || value === undefined ? el('option', { value: '' }, '—') : null,
      spec.values.map(option => el('option', { value: option }, option)));
    input.value = value ?? '';
  } else if (spec.type === 'number' || (spec.type === 'scalar' && typeof value === 'number')) {
    input = el('input', { ...attrs, type: 'number', step: 'any', 'data-kind': 'number',
      ...(spec.min !== undefined && { min: String(spec.min) }) });
    input.value = value ?? '';
  } else if (spec.type === 'scalar' && typeof value === 'boolean') {
    input = el('input', { ...attrs, type: 'checkbox', 'data-kind': 'boolean' });
    input.checked = value;
  } else if (spec.multiline) {
    input = el('textarea', { ...attrs, rows: '3', maxlength: String(spec.max), 'data-kind': 'string' });
    input.value = value ?? '';
  } else {
    input = el('input', { ...attrs, type: 'text', 'data-kind': spec.type === 'id' ? 'id' : 'string',
      ...(spec.max && { maxlength: String(spec.max) }) });
    input.value = value ?? '';
  }
  return el('div', { class: 'edit-field' },
    el('label', { for: id }, label(parts.at(-1)) + (spec.optional ? '' : ' *')), input,
    el('small', { id: id + '-error', class: 'field-error' }));
}

function controls(spec, value, parts, idPrefix) {
  if (spec.type === 'object' || spec.type === 'table') {
    const fields = Object.entries(spec.fields).filter(([key]) => !(parts.length === 0 && key === 'id'))
      .map(([key, child]) => controls(child, value?.[key], [...parts, key], idPrefix));
    return parts.length ? el('fieldset', {}, el('legend', {}, label(parts.at(-1))), fields) : fields;
  }
  if (spec.type === 'list') {
    if (!Array.isArray(value) || !value.length) return null;
    return el('fieldset', {}, el('legend', {}, label(parts.at(-1))),
      value.map((item, index) => controls(spec.items, item, [...parts, String(index)], idPrefix)));
  }
  if (spec.type === 'map') {
    if (value === null || typeof value !== 'object' || !Object.keys(value).length) return null;
    return el('fieldset', {}, el('legend', {}, label(parts.at(-1))),
      Object.entries(value).map(([key, item]) => controls(spec.values, item, [...parts, key], idPrefix)));
  }
  return control(spec, value, parts, idPrefix);
}

export function editForm(path) {
  const target = editablePath(path);
  const section = el('section', { class: 'panel edit-form', 'aria-label': 'Edit file' });
  if (!target) return Object.assign(section, { textContent: 'This file cannot be edited from the Hub.' });
  const kind = editableKinds[target.kind];
  const status = el('p', { role: 'status', class: 'edit-status' });
  const summary = el('div', { 'aria-live': 'polite', class: 'edit-errors' });
  let sha256 = null;
  let draft = null;

  function showErrors(errors) {
    for (const node of section.querySelectorAll('.field-error')) node.textContent = '';
    for (const node of section.querySelectorAll('[aria-invalid]')) node.removeAttribute('aria-invalid');
    const unplaced = [];
    for (const { field, message } of errors) {
      const input = section.querySelector(`[data-field="${CSS.escape(field)}"]`);
      if (input) {
        input.setAttribute('aria-invalid', 'true');
        section.querySelector('#' + CSS.escape(input.id + '-error')).textContent = message;
      } else unplaced.push((field || 'File') + ': ' + message);
    }
    summary.replaceChildren(...(errors.length ? [el('p', {}, errors.length === 1 ? '1 problem to fix.' : errors.length + ' problems to fix.'),
      unplaced.length ? el('ul', {}, unplaced.map(text => el('li', {}, text))) : null] : []));
  }

  async function load() {
    status.textContent = 'Loading…';
    const response = await fetch('/api/content-file?' + new URLSearchParams({ path }));
    const result = await response.json().catch(() => ({}));
    if (!response.ok) {
      section.replaceChildren(empty(result.error || 'Unable to load ' + path + '.'));
      return;
    }
    sha256 = result.sha256;
    draft = structuredClone(result.document);
    render(result.errors);
  }

  async function save(event) {
    event.preventDefault();
    const errors = validateEditable(path, draft);
    showErrors(errors);
    if (errors.length) {
      status.textContent = 'Not saved. Fix the problems first.';
      return;
    }
    status.textContent = 'Saving…';
    const button = event.target.querySelector('button[type="submit"]');
    button.disabled = true;
    let response;
    let result = {};
    try {
      response = await fetch('/api/content-file', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path, sha256, document: draft }),
      });
      result = await response.json().catch(() => ({}));
    } catch {
      status.textContent = 'Not saved: the Hub did not answer. Your draft is kept.';
      return;
    } finally {
      button.disabled = false;
    }
    if (response.ok) {
      sha256 = result.sha256;
      status.replaceChildren('Saved. The change waits for review in ', link('Pending changes', '/production/changes'), '.');
      return;
    }
    if (result.errors) showErrors(result.errors);
    status.replaceChildren('Not saved: ' + (result.error || response.statusText) + ' ',
      response.status === 409 ? el('button', { type: 'button', click: () => load() }, 'Load latest version (discards your draft)') : '');
  }

  function render(errors) {
    const form = el('form', { novalidate: '', submit: save, input: event => {
      const input = event.target.closest('[data-field]');
      if (!input) return;
      setAt(draft, input.dataset.field.split('.'), readControl(input));
      status.textContent = 'Unsaved changes.';
      showErrors(validateEditable(path, draft, { draft: true }));
    } },
    el('p', {}, el('code', {}, 'content/' + path), ' · ', kind.format, ' v', String(kind.version)),
    controls({ type: 'object', fields: kind.fields }, draft, [], 'edit-'),
    summary,
    el('div', { class: 'actions' }, el('button', { type: 'submit' }, 'Save')),
    status);
    section.replaceChildren(el('h2', {}, 'Edit'), form);
    status.textContent = '';
    showErrors(errors);
  }

  section.append(status);
  load().catch(error => section.replaceChildren(empty(error.message)));
  return section;
}
