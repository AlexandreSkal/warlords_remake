---
id: T019
title: Building page with levels and race tech tree
status: review
implementer: codex
reviewer: claude
branch: codex/T019-hub-building-tech-tree
depends_on: [T018]
area: [hub]
scope: [hub/server/schema/**, hub/public/pages/{building,tech-tree}.js, hub/server/tech-tree.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0e from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Building page (level tablist, animations per level) + tech tree (graph, phone list, hero-level and research nodes).

## Scope

`hub/public/pages/{building,tech-tree}.js`, `hub/server/tech-tree.js`, `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Tree builder from fixtures, including unresolved requirements and derived tier. Arrow keys change level. A comment on `levels.1.cost.gold`.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions

- Q13: shared buildings show under every race that lists them, with a "Shared" label, and in the race tech tree.

## From the T016 review (tier rules, decide and test before showing tier)

- A `research:<id>` gate raises the tier to the level of the building
  that holds that research.
- Visiting `X@N` also follows the `requires` of the lower levels of X.
- `vsTag` tags also come from `races/*/hero.json`.
- A non-draft unit needs at least one cost above 0.
- A shared building's own duplicate research id is reported once, not
  once per race; symlinks under `content/` give a warning.
- Add `hub/server/schema/**` and `hub/test/**` to this task's scope for
  these changes.

## Implementer report

Resumed the implementation from WIP commit `59f1ed7` on the task branch.

- `hub/public/pages/building.js` shows level tabs, model and animation
  information, costs and field comments, unlocks, and WBC2 building links.
  Requirements use the race tree to link resolved gates and flag missing ones.
- `hub/public/pages/tech-tree.js` shows dependency edges on desktop and a
  tier list on phones, with the WBC2 tree in an independent panel.
- `hub/server/tech-tree.js` builds the race graph and serves the race tree,
  WBC2 tree, and building GLBs. `hub/server/index.js` has one import and
  one dispatch line for these routes. Review may need to reconcile that
  registration with parallel tasks.
- `hub/server/schema/{index,read-content}.js` follows research and lower
  level prerequisites for tier, recognizes hero tags, checks for a positive
  published unit cost, reports local research duplicates once, and warns
  about skipped symlinks.
- `hub/test/building-tech-tree.test.js` covers tier and graph dependencies,
  including shared buildings across races. `hub/e2e/building-tech-tree.spec.js`
  covers keyboard switching, the nested comment, missing gates, and overflow
  at 360 × 640. Fixtures are in `hub/e2e/fixtures/content/buildings/shared/hall/building.json`
  and `hub/e2e/fixtures/content/races/rangers/race.json`.
  `hub/e2e/router.spec.js` checks the live pages and retains a direct visit
  to the empty building page using an unrecorded building.

Failing output. The tier test was replayed against the schema from `main`
in a temporary directory. The Playwright assertion ran on the WIP before
the requirement rendering change.

```text
✖ research and lower building prerequisites contribute to derived tier
  AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
  1 !== 4
ℹ fail 1

Locator: getByRole('main').getByRole('tabpanel', { name: 'Level 2' }).getByText('Unresolved requirement: missing@3')
Expected: visible
Error: element(s) not found
1 failed
```

Passing output from `hub/`.

```text
npm test
ℹ tests 70
ℹ pass 68
ℹ fail 0
ℹ skipped 2

npm run test:e2e -- --workers=3
1 skipped
42 passed (55.9s)

npm run validate-content
{ "errors": [], "warnings": [], "validatedFiles": 10 }
```

Playwright used Chromium in a temporary browser cache. The three skips
are existing platform-dependent tests. Live WBC2 extraction and building
GLBs remain to be checked on pc-gamer. Building history and shared building
links from the race overview would require changes to the existing Changes
endpoint and race page, respectively.

Git could not stage the resumed work in the sandbox. Creating
`.git/worktrees/warlords-T019/index.lock` failed with `Permission denied`.
The resumed changes and report are left in the worktree.
