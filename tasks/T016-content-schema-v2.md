---
id: T016
title: Content schema v2 and validator
status: changes
implementer: codex
reviewer: claude
branch: codex/T016-content-schema-v2
depends_on: [T002, T005, T014]
area: [hub]
scope: [hub/server/schema/**, hub/server/reference-keys.js, hub/package.json, hub/test/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0b from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Schema v2 + validator (`npm run validate-content`, `GET /api/validate`):
- keys from the systems files; tags, bonuses, `popCost`, `veterancy`, `combatSkill`;
- tier derived; `hero@level` and `research:` requirements;
- reserved ids; secondary-resource warning;
- cross-references;
- stable reference key function.

## Scope

`hub/server/schema/**`, `hub/server/reference-keys.js`, `hub/package.json`, `hub/test/**`

## Acceptance checks (tests first)

Valid fixture passes. Each of these fails with a path: broken reference, unknown armor key, stored `tier`, reserved id. Keys stay stable when rows are reordered; digit-only keys are rejected.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions

- Q4: no WBC2 name check and no allowlist (owner, 2026-12-09).
- Q13: schema for shared buildings (`content/buildings/shared/<bld>/building.json`) and `race.sharedBuildings`; a reference to a missing shared building fails.
- Q6: schema for `content/world/world.json` (regions with `homeRace`, `adjacent`, `benefit`, `map`; `victory.rule`). Adjacency must be symmetric; each race has at most one home region.

## Implementer report

- `hub/server/schema/index.js` validates v2 records and cross-references and derives unit tier.
- `hub/server/schema/read-content.js`, `hub/server/schema/cli.js`, and `hub/package.json` expose `npm run validate-content` with file-relative diagnostics.
- `hub/server/validate-route.js` exposes the JSON handler for `GET /api/validate`.
- `hub/server/reference-keys.js` builds stable keys from extracted record fields.
- `hub/test/schema-v2.test.js`, `hub/test/schema-reference-keys.test.js`, `hub/test/validate-content.test.js`, and `hub/test/fixtures/schema-v2.json` exercise schema validation, reference identity, the CLI and the HTTP handler with small fixtures.

### Red runs

```text
> node --test hub/test/schema-v2.test.js
Error [ERR_MODULE_NOT_FOUND]: Cannot find module '…/hub/server/schema/index.js'
ℹ pass 0
ℹ fail 1

> node --test hub/test/schema-v2.test.js
✖ the roster resolves shared production and research and reports invalid fields by path
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal:
+ actual - expected
+ []
- [ 'races/humans/race.json#sharedBuildings.1', …, 'world/campaign/world.json' ]

✖ the conquest world reports asymmetric borders and repeated home races
✖ research ids must be unique across a race’s shared and local buildings
✖ maps, hero classes and spells report missing linked entities
✖ units report invalid production, damage types and progression inputs

> node --test hub/test/schema-reference-keys.test.js
Error [ERR_MODULE_NOT_FOUND]: Cannot find module '…/hub/server/reference-keys.js'
ℹ pass 0
ℹ fail 1

> node --test hub/test/schema-reference-keys.test.js
✖ numeric-only keys and records missing stable identity are rejected
'hall/2' !== null

> node --test hub/test/validate-content.test.js
✖ the CLI reports malformed content and broken references with relative paths
AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
1 !== 0
```

### Green runs

```text
> npm test
ℹ tests 48
ℹ pass 47
ℹ fail 0
ℹ skipped 1

> npm run test:e2e
1 skipped
16 passed

> python -m unittest
Ran 19 tests
OK (skipped=7)
```

The Hub suites each skipped their existing symlink case on Windows. The
extractor suite skipped seven cases that depend on local game or extracted
data. The CLI passed against the fixture, then exited 1 with both a JSON
error and a missing shared-building reference after mutation.

### Blockers and follow-up

- T017 registers `validateRoute(response, contentRoot)` in the Hub server
  and migrates the v1 content. This task adds no UI pages.
- Tier starts at 1 and uses the highest explicit building-level gate in
  `requires`. Hero and research requirements are validated separately.
- Partial draft records may omit fields whose detailed schemas are still
  pending, including the contents of `veterancy`. The reference helper
  returns `null` when a row lacks the identity required by its dataset.
- Git could not create the worktree’s `index.lock` in the sandbox.
  Changes are present in the worktree and have not been committed or pushed.

Reviewer (Claude), attempt 1, 2026-12-09: **request changes**. Gates
green on pc-gamer (npm test 49/49, e2e 20/20 x2, Python OK). critic-data
and critic-gameplay request changes. Fix in this round:

1. **Blocking - silent skip** (`read-content.js:37-38`): walk every
   `*.json` under the design folders (skip `knowledge/`, `feedback/`,
   `playtests/`). Warn "Unrecognised content file" for anything not read;
   v1 paths (`races/*.json`, `units/**`, `worlds/**`) get "v1 layout,
   migrated by T017". The CLI prints how many files it validated. Test:
   a fixture with `races/humans.json` gets that warning.
2. **Blocking - tier** (`index.js:13-18`): tier = max of the `producedBy`
   level and every `requires` level, following each building level's own
   `requires` through the race catalog (shared buildings included).
   Report a requirement cycle as an error with its path. Tests:
   producedBy only; a chain through another building raises the tier; a
   cycle. Write the rule in a comment at the function and in
   `hub/README.md` is not in scope, so put it in the task Report.
3. Non-draft records (`draft !== true`) require the 5.4-5.6 fields: unit
   `cost`, `buildTime`, `producedBy`, `stats.hits`, `stats.damage`; building
   `levels[].level`, `cost`, `hits`; race `resources`. Drafts may omit
   them. `hits` must be > 0. Test both cases.
4. Unit and neutral-unit `abilities` are not checked against
   `heroes/abilities/` (unit abilities like flying are not hero
   abilities).
5. World per Q6: one `world/world.json` and `world/maps/<map>/map.json`;
   drop the `world/*/world.json` layouts. Reserved ids apply to
   `world/maps/<id>` and `regions[].id`. Repeated `adjacent` entries fail.
6. Warnings: a `bonuses[].vsTag` that no unit has; a cost in a resource the
   race does not collect; a shared building error names the race once
   (no duplicate paths).
7. `validate-route.js`: an exception returns 500 with a generic message.

Moved to later tasks (do not do now): reference-key uniqueness (T024),
hero level cap checks (T020/T022), region connectivity and other nits.
