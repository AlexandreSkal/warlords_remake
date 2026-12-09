---
id: T019
title: Building page with levels and race tech tree
status: done
implementer: codex
reviewer: claude
branch: codex/T019-hub-building-tech-tree
depends_on: [T018]
area: [hub]
scope: [hub/server/schema/**, hub/public/pages/{building,tech-tree}.js, hub/server/tech-tree.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 2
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

### Last review changes

- `hub/server/schema/index.js` counts only resolved building levels toward tier.
- `hub/test/schema-v2.test.js` covers hero tags, published and draft costs,
  shared research duplicates, symlink warnings, both cycle paths, unresolved
  gates, and local building precedence. The old tier test now describes
  resolved levels and unresolved gates.
- `hub/public/pages/tech-tree.js` loads the tree in an independent async panel
  with Retry, draws device-resolution edges inside the scrolling tiers, and
  makes prerequisite destinations focusable.
- `hub/public/pages/building.js` includes units that require the selected level
  in Units unlocked.
- `hub/e2e/building-tech-tree.spec.js` exercises horizontal scrolling, desktop
  tiers and focus, Retry, unlocks, and precedence through both APIs. Small
  fixtures add a local Ranger Post, a shared post with the same ID, and a
  Sentinel that requires the Watch Hall and is produced at the Ranger Post.
  The precedence tests confirm the existing rules in the validator,
  `hub/server/tech-tree.js`, and the `hub/server/index.js` content endpoint.

Failing output before the corresponding product changes:

```text
✖ derived tier uses resolved building levels and ignores unresolved gates and hero levels
  AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal:
  8 !== 2
ℹ fail 1

desktop tree › tiers sit side by side and prerequisite links focus their destination
Expected: "-1"
unexpected value "null"

desktop tree › the edge canvas uses the full scrolling width at device resolution
Received: { "bitmapHeight": false, "bitmapWidth": false, "fullWidth": true }

the tech tree retries a failed request in its own panel
Expected: "Could not load the tech tree."
Error: element(s) not found

a level lists units that require it without being produced there
Expected: visible
Error: element(s) not found
```

The hero tag, cost, shared duplicate, cycle, and validator precedence
checks passed on their first run. Windows denied file symlink creation,
so the new symlink test skipped as intended.

Passing output from `hub/`:

```text
npm test
ℹ tests 79
ℹ pass 76
ℹ fail 0
ℹ skipped 3

npm run test:e2e
1 skipped
51 passed (39.2s)

npm run validate-content
{ "errors": [], "warnings": [], "validatedFiles": 10 }
```

The first parallel unit run hit a timing-sensitive Update hook assertion
(`409 !== 200`), which passed on rerun. Git staging was blocked by
`Permission denied` on `.git/worktrees/warlords-T019/index.lock`. The
changes and report are left in the worktree.

Reviewer (Claude), attempt 1, 2026-12-09: **request changes** (last
round). Rebased on main (T030 merged). pc-gamer: npm test 70/70, e2e
43/43 x2, validate-content clean. critic-ui and critic-gameplay request
changes. Fix:

1. **Blocking - untested rules:** add `node:test` cases for `vsTag` tags
   from `races/*/hero.json`; a non-draft unit with all costs 0 or `{}`
   fails while a draft passes; a shared building listed by two races with
   the same research id on two levels gives exactly one error at the
   building path; a symlink under `content/` gives "Symbolic link
   skipped" (skip on Windows like `tasks.test.js`).
2. An unresolved gate (`missing@3`, unknown building or level) does not
   raise the tier; test it.
3. Cycle tests for the new edges (`hall@2` requires `research:x` held by
   `hall@2`; `hall@1` requires `hall@2`): each cycle reported once at the
   right `requires` path.
4. Tech tree inside `asyncPanel` (inline error + Retry); the edge canvas
   matches its bitmap size (CSS width/height, `devicePixelRatio`) or use
   SVG, so lines stay correct when the tree scrolls sideways.
5. Desktop e2e: tier sections side by side and a "Requires" link goes to
   `#tech-node-...` and moves focus there (`tabindex="-1"`).
6. Race building wins over a shared one with the same id in
   `tech-tree.js`, the validator and `index.js`; "Units unlocked" also
   lists units that `requires` the level. Rename the misleading
   `schema-v2.test.js:38` test.

Later (not now): empty states naming schema and task, research per item,
animation expected-set, Shared badge style, level numbering note.

Reviewer (Claude), attempt 2, 2026-12-09: **approve**. Rebased on main
(T020 merged; `router.spec.js` conflict resolved keeping both sides).
pc-gamer: npm test 79/79, e2e 63/63 x3, validate-content clean.
critic-ui and critic-gameplay approve (items 1-6 fixed). Later items and
nits (research-gated units, Shared badge, redraw on zoom, empty states,
research per item, animation set) moved to T031.
