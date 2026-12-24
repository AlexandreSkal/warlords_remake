// The full balance sheet of a unit, with its rules. Rules can be added from
// the mechanic catalog (with the mechanic's default parameters) and removed;
// each change saves the file with the sha256 that was read.
import { button, el, empty, link } from '../dom.js';
import { armorAttribute, damageAttribute, findSheet, loadBalance, reloadEntry, saveEntry, statAttributes } from '../balance-data.js';
import { asyncPanel } from './panel.js';

const statLabels = { setupPoints: 'Setup points', buildTime: 'Build time', armyPoints: 'Army points' };
const words = key => statLabels[key] ?? key[0].toUpperCase() + key.slice(1);

function attributeLink(attributes, id, text) {
  return attributes.has(id) ? link(text, '/attributes/' + id) : el('span', {}, text);
}

function pairs(items) {
  return el('dl', { class: 'sheet-stats' }, items.map(([term, value]) =>
    el('div', { class: 'stat' }, el('dt', {}, term), el('dd', {}, String(value)))));
}

export function balanceSheetPanel(race, unitId) {
  return asyncPanel('Balance sheet', null, async () => {
    const data = await loadBalance();
    const entry = findSheet(data.units, race, unitId);
    if (!entry) return empty('No balance sheet for this unit yet.');
    const body = el('div');
    const status = el('p', { role: 'status', class: 'edit-status' });

    async function change(rules, message) {
      const document = structuredClone(entry.document);
      if (rules.length) document.rules = rules;
      else delete document.rules;
      status.textContent = 'Saving…';
      try {
        await saveEntry(entry, document, data.catalog);
        status.textContent = message;
        draw();
      } catch (error) {
        status.replaceChildren('Not saved: ' + error.message + '. ',
          error.status === 409 ? button('Load latest version', async () => {
            await reloadEntry(entry);
            draw();
            status.textContent = 'Loaded the latest version.';
          }) : '');
      }
    }

    function rulesList() {
      const rules = entry.document.rules ?? [];
      if (!rules.length) return empty('No rules yet.');
      return el('ul', { class: 'sheet-rules' }, rules.map((rule, index) => {
        const mechanic = data.mechanicsById.get(rule.mechanic);
        const name = mechanic?.name ?? rule.mechanic;
        const params = Object.entries(rule.params ?? {}).map(([key, value]) => key + ': ' + value).join(', ');
        return el('li', {},
          mechanic ? link(name, '/mechanics/' + rule.mechanic) : el('span', { class: 'field-error' }, name + ' (unknown mechanic)'),
          mechanic ? el('span', { class: 'muted' }, ' · ' + mechanic.status) : null,
          params ? el('span', {}, ' · ' + params) : null,
          rule.note ? el('p', { class: 'muted' }, rule.note) : null,
          button('Remove', () => change(rules.filter((_, at) => at !== index), 'Removed ' + name + '.'),
            { class: 'quiet', 'aria-label': 'Remove ' + name }));
      }));
    }

    function addRule() {
      const id = 'sheet-mechanic-' + entry.document.id;
      const options = [...data.mechanicsById.values()].sort((a, b) => a.name.localeCompare(b.name));
      const select = el('select', { id }, options.map(mechanic => el('option', { value: mechanic.id }, mechanic.name)));
      return el('div', { class: 'filters' }, el('label', { for: id }, 'Mechanic'), ' ', select, ' ',
        button('Add rule', () => {
          const mechanic = data.mechanicsById.get(select.value);
          const params = Object.fromEntries((mechanic.parameters ?? [])
            .filter(parameter => parameter.default !== undefined).map(parameter => [parameter.id, parameter.default]));
          const rule = { mechanic: mechanic.id, ...(Object.keys(params).length && { params }) };
          change([...(entry.document.rules ?? []), rule], 'Added ' + mechanic.name + '.');
        }));
    }

    function draw() {
      const { document } = entry;
      const { attributesById: attributes } = data;
      const stats = Object.entries(document.stats ?? {})
        .map(([key, value]) => [attributeLink(attributes, statAttributes[key], words(key)), value]);
      const armor = Object.entries(document.armor ?? {})
        .map(([type, value]) => [attributeLink(attributes, armorAttribute(type), words(type)), value]);
      const cost = Object.entries(document.cost ?? {}).filter(([, value]) => value).map(([kind, value]) => value + ' ' + kind);
      body.replaceChildren(
        el('p', {}, 'Damage type: ', attributeLink(attributes, damageAttribute(document.damageType), document.damageType),
          document.reference ? ' · WBC2 ' + document.reference : '',
          document.tags?.length ? ' · Tags: ' + document.tags.join(', ') : ''),
        document.attributes ? el('div', {}, el('h3', {}, 'Attributes'), pairs(Object.entries(document.attributes)
          .map(([key, value]) => [attributeLink(attributes, key, key.toUpperCase()), value]))) : null,
        el('h3', {}, 'Stats'), pairs(stats),
        armor.length ? el('div', {}, el('h3', {}, 'Armor'), pairs(armor)) : null,
        el('p', {}, 'Cost: ' + (cost.join(', ') || 'free')),
        el('h3', {}, 'Rules'), rulesList(), addRule(), status,
        document.notes ? el('p', { class: 'muted' }, document.notes) : null,
        el('p', {}, link('Edit every field', '/edit/balance/units/' + document.id), ' · ',
          link('Balance table', '/balance?race=' + document.race)));
    }
    draw();
    return body;
  }, 'Could not load the balance sheet.');
}
