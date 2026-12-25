// The matches for an agent (T279):
//   node hub/server/match-cli.js                    the batches and the last matches
//   node hub/server/match-cli.js <id> [--events]    one: findings, both sides each 2 minutes, units
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
import { clock } from '../public/match-analysis.js';
import { loadMatch, loadMatches } from './matches.js';

const folder = resolve(process.env.HUB_MATCHES_DIR || fileURLToPath(new URL('../../../warlords-media/matches', import.meta.url)));
const [id, ...flags] = process.argv.slice(2);
const say = (...parts) => console.log(parts.join(' '));
const tell = ({ level, id: kind, text, side, t, times, places, picture }) => say(' ', level.padEnd(4), kind + ':', text,
  side ? '[side ' + side + ']' : '', t === null || t === undefined ? '' : '[' + clock(t) + ']', times > 1 ? '[' + times + ' times]' : '',
  places?.length ? '[at ' + JSON.stringify(places) + ' m]' : '', picture ? '[' + resolve(folder, picture) + ']' : '');

if (!id) {
  const { matches, batches, broken } = await loadMatches(folder);
  for (const { name, build, matches: many, ended, wins, median, findings } of batches) {
    say('batch', name + ':', many, 'matches, build', build + ',', ended, 'ended, wins by side', JSON.stringify(wins) + ', median', median === null ? '-' : clock(median));
    for (const finding of findings) say(' ', finding.level.padEnd(4), finding.matches + 'x', finding.id + ':', finding.text, finding.example ?? '');
  }
  for (const match of matches.slice(0, 20)) say(match.id, match.kind, match.state, 'winner', match.winner, clock(match.seconds), match.findings.length, 'findings');
  if (broken.length) say('cannot be read:', broken.join(', '));
} else {
  const match = await loadMatch(folder, id);
  if (!match) {
    console.error('No such match in ' + folder);
    process.exit(1);
  }
  say(match.id, match.kind, match.state, 'winner', match.winner, 'after', clock(match.seconds), 'map', match.map, 'seed', match.seed, 'build', match.build);
  match.findings.forEach(tell);
  match.samples.filter((_, index) => index % 8 === 0).forEach(({ t, frame, sides }) => say(clock(t).padStart(6), Math.round(frame) + ' ms', ...sides.map(now =>
    '| ' + now.side + ': stock ' + now.stock.join('/') + ' army ' + now.army + '/' + now.armyLimit + ' soldiers ' + now.soldiers + ' (' + now.idle + ' idle) mines ' + now.mines + ' citadel ' + now.citadel + ' lost ' + now.lost)));
  for (const { side, computer, orders, commands, units } of match.sides) {
    say('side', side, match.kind === 'battle' ? '' : computer ? 'computer' : 'player', orders, 'orders', JSON.stringify(commands));
    for (const [type, tally] of Object.entries(units)) say('  ', type, JSON.stringify(tally));
  }
  if (flags.includes('--events')) for (const { t, side, kind, text, at } of match.events) say(clock(t), side, kind, text, at ? JSON.stringify(at) : '');
}
