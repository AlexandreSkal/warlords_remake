// The id people use for a version (T194): V, the letter of the option it comes
// from, and a number, like VA02. The folder and the references keep vNNN.
// A code is written once and never changes, even when others are deleted.
export const codePattern = /^V([A-Z])(\d{2,})$/;
const optionPattern = /^concept\/option-([a-z])[a-z0-9]*$/;

// Options and the concept made from them are proposals for the same unit and
// share one count per letter; any other slot counts for itself.
export const codeGroup = key => (key === 'concept/character' || key.startsWith('concept/option-') ? 'concept' : key);

const number = id => Number(id.slice(1));

// The letter of the option a version comes from, or null.
function lineOf(art, key, version, seen = new Set()) {
  const own = codePattern.exec(version.code ?? '') ?? optionPattern.exec(key);
  if (own) return own[1].toUpperCase();
  const ref = key + '@' + version.id;
  if (seen.has(ref)) return null;
  seen.add(ref);
  const based = version.basedOn && number(version.basedOn) < number(version.id) ? [key + '@' + version.basedOn] : [];
  for (const origin of [...(version.sources ?? []), ...based]) {
    const [slot, id] = origin.split('@');
    const found = art.slots[slot]?.versions.find(entry => entry.id === id);
    const line = found && lineOf(art, slot, found, seen);
    if (line) return line;
  }
  return null;
}

// Gives a code to every version that comes from an option and has none, oldest
// first. Returns how many were given.
export function assignCodes(art) {
  const all = Object.entries(art.slots).flatMap(([key, slot]) => slot.versions.map(version => ({ key, version })));
  const last = new Map();
  for (const { key, version } of all) {
    const code = codePattern.exec(version.code ?? '');
    const count = code && codeGroup(key) + ' ' + code[1];
    if (code) last.set(count, Math.max(last.get(count) ?? 0, Number(code[2])));
  }
  let given = 0;
  for (const { key, version } of all.filter(entry => !entry.version.code)
    .sort((a, b) => String(a.version.created).localeCompare(String(b.version.created)))) {
    const line = lineOf(art, key, version);
    if (!line) continue;
    const count = codeGroup(key) + ' ' + line;
    last.set(count, (last.get(count) ?? 0) + 1);
    version.code = 'V' + line + String(last.get(count)).padStart(2, '0');
    given += 1;
  }
  return given;
}
