---
id: T017
title: Atomic content layout switch with migration script
status: review
implementer: codex
reviewer: claude
branch: codex/T017-content-layout-switch
depends_on: [T015, T016]
area: [hub]
scope: [content/races/**, content/units/**, content/worlds/**, content/world/**, content/buildings/**, content/models/**, content/feedback/**, hub/scripts/**, hub/server/files.js, hub/server/index.js, hub/server/update-hook.js, hub/public/pages/**, hub/test/**, hub/README.md]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-security]
max_attempts: 2
attempts: 0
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
