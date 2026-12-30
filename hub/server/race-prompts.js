// The chats that are about a whole race and not about one unit (T654): `base` before all the
// others, `tech` beside them and `final` at the end.
import { ownerNote, workRules } from './art-flow.js';

const goals = {
  base: ({ id }) => [
    'Goal: the base of the race, before any of its units and buildings is drawn. Many chats start from it at once, so it must be whole and clear:',
    '1. `content/art/' + id + '/reference.json`: pictures, pages, background and the base prompt, as "Reference first" in art/pipeline/README.md says, with proofs.',
    '2. `content/art/' + id + '/style.json` (body, face, sources, colours, rules) and `art/pipeline/styles/' + id + '.md`: also how its buildings look, their shapes, materials and wear, so that all of them are one base.',
    'What is there already stays, above all what the owner approved: do only what is missing or wrong. The reviewer looks at the proofs side by side: one people, and told apart from the other races. After its `pass` approve the prompt: `node hub/server/art-cli.js approve-prompt ' + id + ' --by reviewer --reason "<why>"`.',
  ],
  tech: ({ id, name }) => [
    'Goal: the tech tree and the rules of ' + name + ', so that the race can be played in Unreal. Other chats make the art of its units and buildings at this moment: touch none of it.',
    '1. `content/balance/buildings/' + id + '.json`, like `humans.json`: every building with its levels, what it needs, prices, times, what it trains and its researches, from the WBC2 data; and the units, heroes among them, that `content/balance/units/` does not have. Validate with `node hub/server/schema/cli.js`.',
    '2. The rules of its units, spells and researches that the game does not have yet: test first, in our own code. What needs a decision of the owner goes to `waits` with the question. Keep `content/mechanics-map/` true.',
    '3. The pictures of its upgrades that are missing: `node hub/server/upgrade-cli.js list ' + id + '`.',
    '4. "Play the ' + name + '" in `content/test-layouts.json`, victory and other lists by race in `content/mechanics/`, and tests as `Warlords.Game.Humans` has them. A unit without art yet shows as the game shows it today.',
    'The names of buildings and units are those of `content/art/` and of the catalog, because the match finds the look by name. The reviewer compares the data with WBC2.',
  ],
  final: ({ id, name }) => [
    'Goal: the last look at ' + name + ', now that all the other chats ended. Play it: `?Race=' + id + '`.',
    '1. Every building is built, every unit and hero trained and every research bought, each by its button and by its key, with tests, as AGENTS.md says. Every one shows its own art, voice, card and effects; the panels are those of the race.',
    '2. Run the Unreal audit and `node hub/server/art-cli.js validate`, and mend what is small.',
    '3. Film a base and an army of the race in the game camera and show them to the reviewer: one people, one base, sizes right beside each other.',
    'What is large and still missing you do not make: list it for the owner.',
  ],
};

const titles = { base: 'the base of the race', tech: 'its tech tree and rules', final: 'the last look in the game' };

// `items` are those that did not end well, for the last chat.
export function buildPartPrompt(race, part, { note = '', items = [] } = {}) {
  return [
    race.name + ': ' + titles[part],
    '',
    'The owner pressed "Do the whole race" in the Warlords Hub for `' + race.id + '`. This is an owner request, and this chat does one part of it.',
    '',
    ...goals[part](race),
    items.length ? 'Not finished by their chats: ' + items.map(({ name, state, left }) => name + ' (' + state + (left.length ? ': ' + left.join(', ') : '') + ')').join('; ') + '.' : '',
    '',
    'Who approves: in this run the reviewer takes the place of the owner. Start the subagent `art-reviewer` anew for each result (`.claude/agents/art-reviewer.md`; if that type is not offered, give a general agent that file as its role), with the paths and the owner\'s note and without your opinion. On `fail` mend each finding and ask again; after two failed tries leave it for the owner.',
    ownerNote(note),
    '',
    ...workRules([
      'Follow AGENTS.md and agents/profiles/claude-manual.md (sections "Runs from the Hub", "Do everything" and "Do the whole race"). Heavy work goes through `agents/with-ram.py`.',
      'The Hub wrote the owner\'s permission into this checkout. First commit the pending change of `content/art/' + race.id + '/reference.json` on main, and only that.',
    ], wholeRules),
    '- When it is merged and pushed, end with `node hub/server/art-cli.js race ' + race.id + ' done ' + part + '`, committed on main; add `--left "<what is missing>"` when something is. The Hub waits for this line and calls you again without it.',
  ].filter((line, index, lines) => line || lines[index - 1]).join('\n');
}

// For every chat of the race.
export const wholeRules = 'Merge into main and push whenever a piece is ready. Other chats of the race work at the same time: merge main often, keep changes in shared files (style.json, shared-parts.json, unit-standard.json, PROGRESS.md) small, and never undo theirs. Do not wait for the owner: what only the owner can decide you write down for the summary and go on with the rest. When Tripo or the image tool is busy or at its limit, do other work and try again later. Do not end your turn while there is work left.';

export const oneOfMany = name => 'This is one of many chats that make the whole race ' + name + ' at the same time ("Do the whole race" in agents/profiles/claude-manual.md). ' + wholeRules
  + ' At most one Tripo model of yours at a time. When credits are out, finish what needs none and end the permission; the owner starts the rest again.';
