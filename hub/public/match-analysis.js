// Reads the record of a match (T279) and says what looks wrong, by fixed rules.
// No DOM here: the pages, the server and server/match-cli.js share it.
export const resources = ['Gold', 'Metal', 'Crystal', 'Stone'];
export const levels = ['bug', 'odd', 'look'];

const minutes = 60;
const rules = {
  fullStore: 5 * minutes, fullShare: 0.9, fullKinds: 2,
  idleArmy: 5 * minutes, idleSoldiers: 10,
  quiet: 10 * minutes,
  backTimes: 3, backShare: 0.5,
  refusedComputer: 20, refusedPlayer: 3,
  stuckBug: 3, gaveUp: 5,
  slowFrame: 33, slowShare: 0.1,
  research: 15 * minutes,
  uneven: 0.05,
  oneUnitKills: 50, oneUnitShare: 0.5, oneUnitTimes: 4,
};

export const clock = seconds => Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0');

/** The longest stretch of samples for which test holds: { from, to } in seconds, or null. */
function longest(samples, test) {
  let best = null;
  let from = null;
  samples.forEach((sample, index) => {
    if (!test(sample)) {
      from = null;
      return;
    }
    from ??= sample.t;
    // It held until the next look, as far as we know.
    const to = samples[index + 1]?.t ?? sample.t;
    if (!best || to - from > best.to - best.from) best = { from, to };
  });
  return best;
}

const ofSide = (sample, number) => sample.sides.find(entry => entry.side === number);
const lasts = (stretch, seconds) => stretch && stretch.to - stretch.from >= seconds;

/** What each type of unit did, over all these sides. */
function tallies(sides) {
  const units = {};
  for (const side of sides) {
    for (const [type, tally] of Object.entries(side.units ?? {})) {
      const total = units[type] ??= { made: 0, lost: 0, killed: 0, dealt: 0, taken: 0 };
      for (const key of Object.keys(total)) total[key] += tally[key] ?? 0;
    }
  }
  return units;
}

export function findings(record) {
  const found = [];
  const add = (level, id, text, extra = {}) => found.push({ level, id, text, side: 0, t: null, ...extra });
  const { samples = [], events = [], problems = [], sides = [] } = record;
  const test = record.kind === 'test'; // some rules are off (T330): only what is broken counts
  const byHand = record.kind === 'player' || test;

  if (record.state === 'running' && record.stale) add('bug', 'crash', 'The game stopped without ending the match.', { t: record.seconds });
  for (const { kind, text, side, times, first, places } of problems) {
    const extra = { side, t: first, times, places };
    if (kind === 'error') add('bug', 'error', text, extra);
    else if (kind === 'warning') add('odd', 'warning', text, extra);
    else if (kind === 'stuck') add(times >= rules.stuckBug ? 'bug' : 'odd', 'stuck', text, extra);
    else if (kind === 'gave up') {
      if (times >= rules.gaveUp) add('odd', 'gave-up', text, extra);
    } else if (kind === 'refused') {
      const player = sides.some(entry => entry.side === side && !entry.computer);
      if (times >= (player ? rules.refusedPlayer : rules.refusedComputer)) add('odd', 'refused', 'Refused again and again: ' + text, extra);
    }
  }
  if (record.state === 'time') add('odd', 'no-end', 'No side won in ' + clock(record.seconds) + '.', { t: record.seconds });

  for (const { side, computer } of test ? [] : sides) {
    const full = longest(samples, sample => {
      const now = ofSide(sample, side);
      return now && now.stock.filter(amount => amount >= now.limit * rules.fullShare).length >= rules.fullKinds;
    });
    if (lasts(full, rules.fullStore)) add('odd', 'full-store', 'Its store stood full for ' + clock(full.to - full.from) + ': it earns more than it spends.', { side, t: full.from });
    const idle = longest(samples, sample => {
      const now = ofSide(sample, side);
      return now && now.soldiers >= rules.idleSoldiers && now.idle >= now.soldiers * 0.9;
    });
    if (lasts(idle, rules.idleArmy)) add('odd', 'idle-army', 'Its army stood without an order for ' + clock(idle.to - idle.from) + '.', { side, t: idle.from });
    if (!computer || record.kind === 'battle') continue;
    const said = events.filter(event => event.kind === 'computer' && event.side === side);
    const attacks = said.filter(event => /^attacks with/.test(event.text)).length;
    const back = said.filter(event => /attack back|goes home/.test(event.text));
    if (back.length >= rules.backTimes && back.length >= attacks * rules.backShare) {
      add('odd', 'called-back', 'It broke off ' + back.length + ' of ' + attacks + ' attacks.', { side, t: back[0].t });
    }
    if (record.seconds >= rules.research && !events.some(event => event.kind === 'researched' && event.side === side)) {
      add('odd', 'no-research', 'It researched nothing.', { side });
    }
  }

  const types = Object.entries(tallies(sides));
  const [made, killed] = ['made', 'killed'].map(key => types.reduce((sum, [, tally]) => sum + tally[key], 0));
  for (const [type, tally] of types) {
    const [ofKills, ofArmy] = [tally.killed / killed, tally.made / made];
    if (killed >= rules.oneUnitKills && ofKills >= rules.oneUnitShare && ofKills >= ofArmy * rules.oneUnitTimes) {
      add('odd', 'one-unit', type + ' made ' + Math.round(ofKills * 100) + '% of the kills with ' + Math.round(ofArmy * 100) + '% of the units.');
    }
  }

  const dead = sample => sample.sides.reduce((sum, entry) => sum + entry.lost, 0);
  const changes = samples.map((sample, index) => ({ t: sample.t, same: index > 0 && dead(sample) === dead(samples[index - 1]) }));
  const quiet = longest(changes.filter(({ t }) => t >= rules.quiet), ({ same }) => same);
  if (record.kind !== 'battle' && !test && lasts(quiet, rules.quiet)) add('odd', 'quiet', 'Nobody died for ' + clock(quiet.to - quiet.from) + '.', { t: quiet.from });
  if (byHand) {
    const slow = samples.filter(({ frame }) => frame > rules.slowFrame);
    if (slow.length && slow.length >= samples.length * rules.slowShare) {
      const worst = slow.reduce((a, b) => (b.frame > a.frame ? b : a));
      add('bug', 'slow', 'Slow: ' + Math.round(1000 / worst.frame) + ' frames a second at the worst.', { t: worst.t });
    }
  }
  for (const { t, side, text, at } of events.filter(({ kind }) => kind === 'mark')) {
    add('look', 'mark', 'Marked by the player.', { t, side, picture: text || null, places: at ? [at] : [] });
  }
  return found.sort((a, b) => levels.indexOf(a.level) - levels.indexOf(b.level));
}

export const stateOf = record => (record.state === 'running' && record.stale ? 'crash' : record.state);

export function summary(record) {
  const { id, kind, started, map, seed, seconds, winner, build, batch } = record;
  return { id, kind, started, map, seed, seconds, winner, build, batch, state: stateOf(record), findings: findings(record),
    sides: record.sides.map(({ side, race, computer, level, units }) => ({ side, race, computer, ...(level && { level }), units: units ?? {} })) };
}

/** How likely a fair coin is to split at least this unevenly. */
export function chance(wins, games) {
  let term = 0.5 ** games;
  const each = Array.from({ length: games + 1 }, (_, k) => {
    const now = term;
    term *= (games - k) / (k + 1);
    return now;
  });
  return Math.min(1, each.reduce((sum, part) => (part <= each[wins] * (1 + 1e-9) ? sum + part : sum), 0));
}

export function sumUp(matches) {
  const ended = matches.filter(({ state }) => state === 'won');
  const wins = {};
  for (const { winner } of ended) wins[winner] = (wins[winner] ?? 0) + 1;
  const times = ended.map(({ seconds }) => seconds).sort((a, b) => a - b);
  const units = tallies(matches.flatMap(({ sides }) => sides));
  const kinds = new Map();
  for (const match of matches) {
    const seen = new Set();
    for (const { id, level, text } of match.findings) {
      if (id === 'mark' || seen.has(id)) continue;
      seen.add(id);
      const kind = kinds.get(id) ?? { id, level, text, matches: 0, example: match.id };
      if (levels.indexOf(level) < levels.indexOf(kind.level)) Object.assign(kind, { level, text, example: match.id });
      kind.matches += 1;
      kinds.set(id, kind);
    }
  }
  const all = [...kinds.values()];
  const two = new Set(ended.flatMap(({ sides }) => sides.map(({ side }) => side)));
  if (two.size === 2) {
    const [side, most] = Object.entries(wins).sort((a, b) => b[1] - a[1])[0];
    if (chance(most, ended.length) < rules.uneven) {
      all.push({ id: 'one-side', level: 'odd', text: 'Side ' + side + ' won ' + most + ' of ' + ended.length + ': too uneven for chance.', matches: most, example: null });
    }
  }
  all.sort((a, b) => levels.indexOf(a.level) - levels.indexOf(b.level) || b.matches - a.matches);
  const middle = times.length >> 1;
  return { matches: matches.length, ended: ended.length, wins, units, findings: all,
    median: times.length ? (times.length % 2 ? times[middle] : (times[middle - 1] + times[middle]) / 2) : null };
}
