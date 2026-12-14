---
id: T023
title: Balance views
status: changes
implementer: codex
reviewer: claude
branch: codex/T023-hub-balance-views
depends_on: [T020, T022, T026]
area: [hub]
scope: [hub/public/pages/{system,races,race,unit,hero-class}.js, hub/server/balance-route.js, hub/server/index.js, hub/public/components/{matrix,power-curve,counter-coverage,hero-vs-army}.js, hub/server/models/**, hub/server/schema/**, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0i from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

**Balance views** (new, gameplay 1 and 6):
- effective damage matrix (DPS per cost) on `/systems/combat`;
- cost/power curve on `/races`;
- counter coverage on race pages;
- "Effective against" on unit pages;
- hero vs army table with target bands from decisions;
- text status for each.

## Scope

`hub/public/components/{matrix,power-curve,counter-coverage,hero-vs-army}.js`, `hub/server/models/**`, `hub/server/schema/**`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

`balance.js` on fixtures: matrix values, a race with no answer to a tag gets flagged, hero power outside the band is flagged. The phone view of the matrix scrolls inside its box.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Prerequisites from the T022 review (do first, with tests)

- Minimum damage: decide and document whether the floor applies per hit
  (expected value over min..max) or to the average; `combat-model.js`
  comment and code agree.
- Tag bonuses: add an attacker-side condition (`{attackerTag, vsTag,
  multiplier}`) and decide how a global and a unit bonus on the same tag
  combine (no silent x9); test both.
- Fixed-number tests for the `percentage` and `flat` armor models and a
  `RangeError` for an unknown model; one rule for negative armor.
- `combat.json` without `armorCurve` or `hitChance` gives a validation
  error, not a TypeError; a damage type not in `damageTypes` warns.
- `xpForLevel` and spell mastery reject levels below 1 (`RangeError`).
- Comment in the models: these are expected values for Hub analysis, not
  the lockstep sim formula (float vs fixed-point is still an open
  question in `simulation-architecture.md`).
- `combatOutcome` gives damage per hit; the DPS-per-cost matrix adds
  attack interval and cost itself.
- Add `hub/server/models/**` and `hub/server/schema/**` to the scope.

## Implementer report

- `hub/server/models/{combat-model,progression-model,spell-model,balance}.js` and
  `hub/server/schema/index.js` implement the analysis rules and validation.
- `hub/server/balance-route.js` serves `GET /api/balance`. Registration in
  `hub/server/index.js` adds one import and one dispatch line. The reviewer
  can resolve conflicts on those lines.
- `hub/public/components/{matrix,power-curve,counter-coverage,hero-vs-army}.js`
  contain the renderers, including the unit matchups in `counter-coverage.js`
  and the roster matrix in `power-curve.js`.
- `hub/test/balance*.test.js`, `hub/test/fixtures/balance.json`,
  `hub/test/fixtures/balance-content/**`, `hub/test/schema-v2.test.js`,
  `hub/test/fixtures/schema-v2.json` and `hub/e2e/balance-views.spec.js`
  cover the models, route, schema and phone layout with small fixtures.

### Red runs before implementation

```text
node --test hub/test/balance-combat.test.js
fail 2
AssertionError: 18 !== 4
AssertionError: 40 !== 10

node --test hub/test/balance-levels.test.js
fail 1
AssertionError: Missing expected exception (RangeError).

node --test hub/test/balance-schema.test.js
fail 1
actual:   ['races/guard/units/scout/unit.json#stats.damage.type']
expected: ['systems/combat.json#armorCurve', 'systems/combat.json#hitChance']

node --test hub/test/balance.test.js
ERR_MODULE_NOT_FOUND: Cannot find module 'hub/server/models/balance.js'
TypeError: counterCoverage is not a function
TypeError: heroVsArmy is not a function
TypeError: powerCurve is not a function
TypeError: effectiveAgainst is not a function

node --test hub/test/balance-route.test.js
ERR_MODULE_NOT_FOUND: Cannot find module 'hub/server/balance-route.js'

npm run test:e2e -- balance-views.spec.js
Error: the Hub serves the damage matrix component
Expected: true
Received: false
```

### Passing runs from hub/

```text
npm test
tests 110, pass 107, fail 0, cancelled 0, skipped 3

npm run test:e2e
105 passed, 2 skipped

npm run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}
```

All three commands exited 0. Playwright used its Chromium headless shell
installed within the worktree. The full runs retained the existing skips.
The UTF-8 check passed across all changed files, and `git diff --check`
passed.

### Analysis choices and open items

- The minimum damage floor applies to the armored average on a landed hit.
  A matching unit bonus takes precedence over a global bonus for the same
  target tag. Bonuses against different tags multiply. Negative armor
  counts as zero for every model.
- `attackInterval` is measured in seconds and defaults to 1 for earlier
  records. Resources have equal weight in summed cost. Power is average
  DPS dealt to enemy units multiplied by the unit's hits. The tier outlier flag compares
  each unit against alternatives in its race and tier.
- The hero table reads a tier-to-minimum-level map from `tierLevels` in
  `systems/progression.json`. It reads an inclusive `heroShare: [min, max]`
  fraction from the decided `design/decisions/hero-army-power.md`. Army
  power sums one unit of each type in the same race and tier. Incomplete
  combat, tier or decision inputs have explicit text states. The sample
  band lives only in the test fixture.
- The five destination page modules (`system.js`, `races.js`, `race.js`,
  `unit.js` and `hero-class.js`) need scope approval for the calls that
  mount the components. Playwright mounts the components in the existing
  Hub shell and checks the results and overflow through named landmarks.
- Git could not create the task worktree's `index.lock` inside the sandbox.
  The verified changes and this report are in the worktree.

Reviewer (Claude), attempt 1, 2026-12-14: **request changes** (last
round). pc-gamer: npm test 110/110, e2e 107/107 x2. critic-gameplay
requests changes. The five page modules, the route and `index.js` are now
in scope. Fix:

1. **Blocking - wiring**: mount the components on their five pages as the
   Goal lists them. e2e on the real routes, with empty states.
2. **Blocking - hero share** (`balance.js:100-113`): hero power grows with
   the square of strength, the army is a linear sum. Convert the hero to
   equivalent average units (the number of units attacking together that
   it ties with) and compare with an army size declared in data. Show the
   formula; test the tie (a hero equal to 10 units against 10 units is
   50%).
3. **Blocking - power curve** (`balance.js:68`): one common target set for
   every race. Identical units in two races have equal power; one
   populated race still gives a curve. Update the text in
   `power-curve.js:78`.
4. **Blocking - missing data** (`balance.js:10`, `:53-54`): a target needs
   `hits > 0`; with no computable candidate show "Insufficient combat
   data", not "No counter".
5. A missing `attackInterval` is shown as an assumption (1 s), not used
   silently. With fewer than 6 targets a unit is not both best and worst.
6. `tierLevels`, army size and the hero share band have no owner decision
   yet: without them in data show "No band set", never a made-up default.
