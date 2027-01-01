// Before and after of a movement (T727): which versions to play and how fast. No page here.
const pause = 0.6; // Seconds between two blows.

// The clips of a unit that have a 3D model to play, with the versions that do.
export function motionClips(art) {
  return Object.entries(art.slots).filter(([key]) => key.startsWith('animation/')).map(([key, slot]) => ({
    key, name: key.slice('animation/'.length), approved: slot.approved,
    versions: slot.versions.filter(version => version.files.some(file => file.kind === 'model')),
  })).filter(clip => clip.versions.length).sort((a, b) => a.name.localeCompare(b.name));
}

// What to play side by side: what was asked for, or the approved version against the newest one.
export function pairOf({ versions, approved }, asked = {}) {
  const has = id => versions.some(version => version.id === id);
  const after = has(asked.after) ? asked.after : versions.at(-1).id;
  const older = versions.filter(version => version.id !== after);
  const before = has(asked.before) ? asked.before : older.find(version => version.id === approved)?.id ?? older.at(-1)?.id ?? after;
  return { before, after };
}

const clipOf = (clip, id) => clip.versions.find(version => version.id === id)?.tool?.clip;

// How much faster than its own time a clip plays in the match. A blow always takes the time of the rules, so an older one
// without that note gets it from the newest; other clips without it play as they were made.
export function rateOf(clip, id, seconds) {
  const own = clipOf(clip, id)?.seconds ?? (!loops(clip.name) ? clip.versions.findLast(version => version.tool?.clip?.seconds)?.tool.clip.seconds : null);
  return own ? seconds / own : 1;
}

// Metres the ground goes by in one loop, or 0.
export const strideOf = (clip, id) => clipOf(clip, id)?.stride ?? 0;

export const loops = name => !/^(attack|death)(-|$)/.test(name);

// Time since this blow began, the pause after it too: its dust still hangs then.
export const roundAt = (time, seconds) => time % (seconds + pause);

// Time inside a clip after `time` seconds of playing.
export function phaseAt(time, seconds, loop) {
  return loop ? time % seconds : Math.min(time % (seconds + pause), seconds);
}

export function motionUrl(art, query = {}) {
  const search = new URLSearchParams(Object.entries(query).filter(([, value]) => value));
  return '/production/art/' + art.race + '/' + art.unit + '/motion' + (search.size ? '?' + search : '');
}
