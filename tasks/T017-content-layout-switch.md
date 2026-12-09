---
id: T017
title: Atomic content layout switch with migration script
status: done
implementer: codex
reviewer: claude
branch: codex/T017-content-layout-switch
depends_on: [T015, T016]
area: [hub]
scope: [hub/e2e/**, hub/public/components/comments.js, content/races/**, content/units/**, content/worlds/**, content/world/**, content/buildings/**, content/models/**, content/feedback/**, hub/scripts/**, hub/server/files.js, hub/server/index.js, hub/server/update-hook.js, hub/public/pages/**, hub/test/**, hub/README.md]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-security]
max_attempts: 2
attempts: 2
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0c from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

**Atomic layout switch.**
- Migration script (`git mv`, `--dry-run`, safe to run twice): rewrites feedback targets and adds `target.legacy`; drops `damageCalculation` (non-default text → `notes`) and `race.worlds` (written to the report).
- Switches the loader and `validTarget` (nested dotted fields, array indices).
- **Adapts the old pages so the current e2e stays green (F6).**
- Update hook: edit scopes limited to `*.json` under the new folders, validator run after each Update with the result in the log.
- README "Design content".

## Scope

`content/races/**`, `content/units/**`, `content/worlds/**`, `content/world/**`, `content/models/**`, `content/feedback/**`, `hub/scripts/**`, `hub/server/files.js`, `hub/server/index.js`, `hub/server/update-hook.js`, `hub/public/pages/**` (adaptation only), `hub/test/**`, `hub/README.md`

## Acceptance checks (tests first)

One fixture comment per old target kind passes `validTarget` after migration, keeping id, status and timestamps. A second run changes nothing. The hook's allowed tools match the new scopes and allow no `.glb` edits. Existing e2e green.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions

- Q4: keep the current unit names; no WBC2 rule in the Update prompt.
- Q6: `content/worlds/**` moves to `content/world/` (world map with regions and maps per region).
- Q13: create `content/buildings/shared/` (empty is fine).

## From the T016 review

- Wire `hub/server/validate-route.js` as `GET /api/validate`; an exception
  returns 500 with a generic message (test it).
- After the migration, `npm run validate-content` on the real content
  gives no "v1 layout" warnings and no errors.

## Implementer report

- `hub/scripts/migrate-content.js` previews and migrates records, models
  and feedback. It reports removed race assignments and keeps original
  targets in `target.legacy` when a target changes or needs review.
- Migrated both races and all six units to `content/races/`. Merged
  Borderlands into `content/world/world.json` with a draft battle map.
  Moved the empty model-directory placeholder to `content/buildings/shared/`.
  The old Humans assignment became the Borderlands home region. Demons had
  no assignment. The draft region has no neighbours and a neutral benefit.
- `hub/server/{files,index,update-hook}.js` load the nested design
  records, accept dotted fields and array indices, serve entity models,
  expose `GET /api/validate`, and log validation after Update. Claude's
  edit permissions are limited to JSON in the design and feedback folders.
- Adapted `hub/public/pages/{design,levels,models}.js` and the Design
  content and Update sections of `hub/README.md`. The older pages
  still work with the v1 roots used by the existing Playwright fixtures.
- Updated `hub/test/{files,update-hook}.test.js` and added
  `hub/test/content-migration.test.js` with
  `hub/test/fixtures/legacy-targets.json`. The migration test posts each
  migrated target to the feedback API and checks metadata, model bytes,
  invalid array fields, dry-run and second-run file contents.

Initial red runs, relevant output:

```text
node --test hub/test/content-migration.test.js
✖ migrates legacy content and feedback once, with a read-only dry run
Error: Cannot find module '…\hub\scripts\migrate-content.js'
ℹ pass 0
ℹ fail 1

node --test --test-name-pattern='validation reports|scoped tools' hub/test/update-hook.test.js
✖ Update launches Claude with scoped tools and logs the pending feedback run
AssertionError [ERR_ASSERTION]: The input did not match the regular expression /^update-.*\.log$/. Input:
''

node --test --test-name-pattern='validation reports' hub/test/update-hook.test.js
✖ validation reports the configured content and hides unexpected errors
404 !== 200
```

Final green runs, summary output:

```text
npm test
ℹ tests 63
ℹ pass 61
ℹ fail 0
ℹ skipped 2

npm run test:e2e
1 skipped
28 passed (22.9s)

npm run validate-content
{
  "errors": [],
  "warnings": [],
  "validatedFiles": 10
}

node hub/scripts/migrate-content.js
No changes.
```

The Windows runs skipped three existing checks for symbolic links. Models
and reference feedback were exercised with small fixtures. The real
worktree had no model binaries or feedback comments to migrate. Reference
indices without a unique stable key in the supplied historical extraction
are marked unresolved, including unmatched manual rows.

The sandbox rejected `git mv`, staging and commit with
`Unable to create '.../worktrees/warlords-T017/index.lock': Permission denied`.
The migration and this report remain in the current worktree for the
reviewer to commit.

### Last changes round

- `hub/public/pages/levels.js` lists regions, labels missing maps and
  exposes comments on each region, its description and its available map.
- `hub/public/components/comments.js` matches both stored targets by path
  and field and shows moved and unresolved notices. The matched manual
  page in `hub/public/pages/reference.js` supplies an explicit alternate
  target so earlier manual heading comments still appear.
- `hub/e2e/fixtures/content/` now uses v2 paths for Rangers, Scout,
  Frontier and River Crossing. `hub/e2e/feedback.spec.js` uses the new
  race path. `hub/e2e/content-layout.spec.js` covers the legacy URL routes
  on a 360 × 640 viewport, region feedback and comment history.
- `hub/scripts/migrate-content.js` skips numeric reference targets without
  an extraction and retries unresolved targets. It rejects orphan units
  and duplicate region IDs, maps a legacy maps comment to its first
  region's map and removes empty source directories. It records a
  checkpoint after writing the new layout and feedback so a rerun can
  finish deleting sources after an interruption.
- `hub/test/content-migration.test.js` and
  `hub/test/fixtures/legacy-targets.json` cover those cases, a world with
  two maps and a comment on default damage text whose migrated field is
  `null`. The default-text case already passed with the existing behavior.

Failing runs, relevant output:

```text
✖ rejects orphan units without changing their source
  Expected "actual" to be strictly unequal to: 0
✖ migrates legacy content and feedback once, with a read-only dry run
  + field: 'regions'
  - field: 'regions.0.map'
✖ rejects colliding region ids before writing the campaign
  Expected "actual" to be strictly unequal to: 0
✖ skips reference indices without an extraction and retries unresolved targets
  The input did not match the regular expression /skipped \(no --reference\)/
✖ resumes after an interruption during source cleanup
  Error: Cannot migrate orphan units: test
✖ a v2 world shows regions and counts comments on the region description
  Comment on Riverlands: Expected visible, element(s) not found
✖ comment history finds legacy targets by field and explains moved and unresolved comments
  Expected: "Comment (2)"
  Received: "Comment (1)"
```

Final runs in `hub/`, using `npm.cmd` on Windows:

```text
npm test
ℹ tests 67
ℹ pass 65
ℹ fail 0
ℹ skipped 2

npm run test:e2e
1 skipped
31 passed (24.9s)

npm run validate-content
{
  "errors": [],
  "warnings": [],
  "validatedFiles": 10
}
```

Windows skipped three existing symlink checks. Staging the migration and
UI changes failed with `Unable to create '.../worktrees/warlords-T017/index.lock': Permission denied`.
The changes remain in the worktree.

Reviewer (Claude), attempt 1, 2026-12-09: **request changes** (last
round). pc-gamer: npm test 63/63, e2e 29/29 x3, validate-content 10 files
clean; the script's dry-run, run and rerun work, and fake UUID comments
were rewritten with `target.legacy`. critic-data and critic-security
approve; critic-ui requests changes. Fix:

1. **Blocking - world comments hidden** (`hub/public/pages/levels.js:16-20`):
   render each region with a heading Comment button on `regions.<i>` and a
   Description section on `regions.<i>.description`. Label the list
   "Regions"; a region whose map is missing reads "<name> (no map)". Test
   that a comment saved to `regions.0.description` is counted on that
   button.
2. Show moved comments: `comments.js` matches on `item.target.legacy`
   (not a dead `legacyPath`) and the history shows "moved from <legacy
   path>"; an `unresolved` comment shows a notice. Remove the dead
   parameter.
3. e2e on the v2 layout: switch `hub/e2e/fixtures/content/` to v2 (one
   race, one unit, `world/world.json`, one map) and cover
   `/design/races/<r>/<u>`, `/levels/<world>` and `/models/<r>/<u>` with
   role and label locators (headings, stat and map names, "Comment on
   <label>" buttons).
4. Migration script: without `--reference`, leave reference targets
   unchanged and report "skipped (no --reference)"; a target that is only
   `unresolved` is retried. Remove source folders left empty (report
   it). A `units/<race>/` with no `races/<race>.json` prints "orphan
   units" and fails. Duplicate region ids fail. A comment on world `maps`
   maps to `regions.<i>.map`.
5. Tests: default-text `damageCalculation` -> field `null`; orphan units;
   a world with two maps; a rerun after a run that stopped halfway.

Later (not now): per-id Edit rules for feedback in the Update hook,
key-index cache for reference targets.

Reviewer (Claude), attempt 2, 2026-12-09: **approve**. pc-gamer: npm test
67/67, e2e 32/32 x3, validate-content clean; migration on main's content
matches the committed layout, removes empty folders, rerun "No changes.";
a migrated world comment shows on "Comment on Description" with "moved
from worlds/borderlands.json". critic-ui and critic-data approve.
Follow-ups moved to T021.
