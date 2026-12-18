// Balance sheets, mechanics and attributes as the Hub pages use them. Saves go
// through the T099 route with the sha256 that was read, so a file changed on
// disk is never overwritten (409).
import { api } from './api.js';
import { mechanicCatalog, validateEditable } from './editable.js';

export const statAttributes = {
  hits: 'hits', combat: 'combat', damage: 'damage', speed: 'speed', range: 'range', view: 'view',
  setupPoints: 'setup-points', buildTime: 'build-time', armyPoints: 'army-points',
};
export const armorAttribute = type => type + '-armor';
export const damageAttribute = type => type + '-damage';


export async function loadBalance() {
  const data = await api('/api/balance');
  const mechanics = new Map(data.mechanics.map(entry => [entry.document.id, entry.document]));
  const attributes = new Map(data.attributes.map(entry => [entry.document.id, entry.document]));
  return { ...data, mechanicsById: mechanics, attributesById: attributes,
    catalog: mechanicCatalog(data.mechanics.map(entry => entry.document)) };
}

// The sheet shown on /races/<race>/units/<unit>: same race (or listed in
// races) and the same id or WBC2 code.
export function findSheet(units, race, unitId) {
  return units.find(({ document }) => (document.race === race || document.races?.includes(race)) &&
    (document.id === unitId || document.reference?.toLowerCase() === unitId)) ?? null;
}

// Saves `document` over `entry` (from /api/balance or /api/content-file).
// Resolves to the new sha256; rejects with { status, message, errors }.
export async function saveEntry(entry, document, catalog) {
  const errors = validateEditable(entry.path, document, { catalog });
  if (errors.length) throw { status: 400, message: errors.map(error => error.message).join('; '), errors };
  let response;
  try {
    response = await fetch('/api/content-file', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ path: entry.path, sha256: entry.sha256, document }),
    });
  } catch {
    throw { status: 0, message: 'the Hub did not answer' };
  }
  const result = await response.json().catch(() => ({}));
  if (!response.ok) throw { status: response.status, message: result.error || response.statusText, errors: result.errors };
  entry.sha256 = result.sha256;
  entry.document = document;
  return result.sha256;
}

export async function reloadEntry(entry) {
  const fresh = await api('/api/content-file?' + new URLSearchParams({ path: entry.path }));
  entry.sha256 = fresh.sha256;
  entry.document = fresh.document;
  return entry;
}
