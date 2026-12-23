// What the art pages say about a version, for people (T149). No DOM here.

const taskMark = /\s*\([^()]*\b[Tr]\d{3}\b[^()]*\)/g;

// The one line beside a picture: the first statement of the note, without task numbers.
export function summarise(note) {
  const text = String(note ?? '').replace(taskMark, '').replace(/\bT\d{3}\s+/g, '').trim();
  const first = text.split(/;|\.(?:\s|$)/)[0].trim();
  return first.charAt(0).toUpperCase() + first.slice(1);
}

const checkTitles = { pass: 'Passed its check', soft_fail: 'Usable, with points to watch', hard_fail: 'Failed its check' };
const show = value => (typeof value === 'object' ? JSON.stringify(value) : String(value));

// Everything recorded about a version, sorted by subject for the Details dialog.
export function describe(version) {
  const { references = [], provider, settings, prompt, ...rest } = version.tool ?? {};
  const { verdict } = version;
  return {
    about: version.note ?? '',
    inspiration: [references].flat().map(show),
    check: verdict ? { title: checkTitles[verdict.result] ?? verdict.result, reason: verdict.reason ?? '' } : null,
    made: [provider, settings].filter(Boolean).map(show),
    prompt: prompt ? show(prompt) : '',
    technical: Object.entries(rest).map(([key, value]) => [key, show(value)]),
  };
}
