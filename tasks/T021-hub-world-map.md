---
id: T021
title: World conquest map, regions and neutrals
status: done
implementer: codex
reviewer: claude
branch: codex/T021-hub-world-map
depends_on: [T018]
area: [hub]
scope: [hub/public/pages/{world,map,campaign,neutral}.js, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 2
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0g from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

World, maps, campaign, neutral units and objects.

## Scope

`hub/public/pages/{world,map,campaign,neutral}.js`, `hub/e2e/**`

## Acceptance checks (tests first)

A map lists its neutral objects, campaign region links work, a reserved id is rejected (via T0b).

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions (Q6, replaces the campaign page)

World map page: regions, adjacency, home region per race, benefit per region, victory rule (control every region). Region page links its battle map. Neutral units and objects as in 5.10.

## From the T017 review

- Region buttons name the region ("Comment on <region> description",
  "... map"); a world with no regions shows "No regions yet."; map names
  link to the map page.
- Migration nits (`hub/scripts/migrate-content.js`): a legacy field
  `maps.<n>` maps to `regions.<prefix+n>.map`; with several maps, region
  names include the map name; the interrupted-run checkpoint lives at the
  content root, not in `world/`.
- e2e fixture: the unresolved comment's `legacy` equals its target.
- `components/page.js`: rename `legacyPath` to `alternateTarget`.
- Add `hub/scripts/**`, `hub/public/components/**` and `hub/test/**` to
  this task's scope.

## Implementer report

### Changed files

- `hub/public/pages/{campaign,map,neutral}.js` and
  `hub/public/components/world-page.js` render the conquest overview,
  region details, battle maps and the neutral catalogue. Region and map
  links use the existing routes. Regions show their adjacency, home race,
  benefit and battle map. The existing `world.js` delegates to the shared
  world renderer.
- `hub/public/components/{page,model-panel}.js` use the
  `alternateTarget` name and let the neutral detail pages reuse the model
  viewer.
- `hub/server/world-route.js` handles neutral catalogue reads, map previews
  and neutral GLB models and thumbnails. `hub/server/index.js` has one
  import and one GET dispatch line for the new module.
- `hub/scripts/migrate-content.js` maps indexed legacy map comments to
  their regions, includes battle map names in multi-map region names and
  keeps the cleanup checkpoint at the content root.
- `hub/test/content-migration.test.js` and
  `hub/e2e/{world-map,content-layout,router}.spec.js` cover migration and
  navigation with small JSON, PNG and GLB fixtures under
  `hub/e2e/fixtures/content/{neutral,world,systems}/`. The T0b schema test
  for reserved region and map IDs passed in the unit suite.

### Red runs

The resumed WIP already contained the initial world and battle map
implementation. These excerpts are from the tests run before completing
the migration and neutral pages.

```text
node --test --test-name-pattern='indexed map|interruption' test/content-migration.test.js
✖ indexed map comments follow their specific conquest region
+   field: 'regions.1.maps.1',
-   field: 'regions.2.map',
✖ resumes after an interruption during source cleanup
AssertionError [ERR_ASSERTION]: The expression evaluated to a falsy value:
  assert.ok((await readdir(root)).includes('.migration-cleanup.json'))
ℹ pass 0
ℹ fail 2
```

```text
npm run test:e2e -- world-map.spec.js
Locator: getByRole('main').getByRole('heading', { name: 'Gold Mine', level: 1 })
Expected: visible
Error: element(s) not found
waiting for getByRole('main').getByRole('link', { name: 'Neutral units', exact: true })
Test timeout of 30000ms exceeded.
```

The same E2E run exposed an ambiguous Riverlands link locator. Limiting it
to the region heading distinguishes the region link from the adjacency link.

### Green runs

```text
node --test --test-name-pattern='indexed map|interruption' test/content-migration.test.js
ℹ pass 2
ℹ fail 0

npm test
ℹ tests 69
ℹ pass 67
ℹ fail 0
ℹ skipped 2

npm run test:e2e
1 skipped
43 passed

npm run validate-content
{ "errors": [], "warnings": [], "validatedFiles": 10 }

npm run validate-content (HUB_CONTENT_DIR set to the E2E fixtures)
{ "errors": [], "warnings": [], "validatedFiles": 9 }
```

### Blockers and open questions

- Windows denied Git access to the worktree index lock during `git add`.
  The existing WIP commit is intact. The follow-up edits, fixtures and
  this report are in the worktree.
- The Windows environment skipped the three symlink checks. Game files
  and extracted data were unavailable here. Playwright used a local
  browser install under the ignored `hub/node_modules/` directory.
- The existing Update timeout test once returned HTTP 409 where it
  expected 200 while Playwright was running. The full unit suite passed on
  its own.
- Neutral records have no comment controls on their detail pages. The
  shared feedback target validator would need to recognize the neutral
  catalogue, which requires a server change beyond the route registration.

### Final changes round

- `hub/public/components/world-page.js` hides the map comment button for
  a region with no battle map. `hub/e2e/world-map.spec.js` and
  `hub/e2e/fixtures/content/world/world.json` cover a third region with
  `map: null` and the empty-regions state at 360 × 640.
- `hub/test/content-migration.test.js` verifies that `maps.5` retains its
  original target in `legacy` and becomes unresolved.
- `hub/e2e/reference.spec.js` checks the unresolved notice in the history
  of the matching reference comment button.
- `hub/server/world-route.js` skips malformed neutral JSON with a warning
  and warns on an explicit ID mismatch, retaining folder-based routing.
  `hub/test/world-route.test.js` checks that the catalogue still returns
  HTTP 200 with the usable record and both warnings.

Red runs before product changes:

```text
npm run test:e2e -- world-map.spec.js -g 'without a battle map'
Locator: getByRole('button', { name: 'Comment on South Marsh map', exact: true })
Expected: 0
Received: 1
1 failed

node --test test/world-route.test.js
SyntaxError: Expected property name or '}' in JSON at position 2 (line 1 column 3)
ℹ pass 0
ℹ fail 1
```

The empty world, out-of-range migration and unresolved reference cases
cover existing behavior.

```text
node --test test/world-route.test.js
ℹ pass 1
ℹ fail 0

npm test
ℹ tests 85
ℹ pass 82
ℹ fail 0
ℹ skipped 3

npm run test:e2e -- --workers=3
1 skipped
73 passed (1.3m)

npm run validate-content
{ "errors": [], "warnings": [], "validatedFiles": 10 }
```

- Windows skipped four symlink checks across the two suites.
- An additional validation run against the E2E fixture tree reported the
  required `regions.2.map: null` as an unknown reference and also
  reported the existing unresolved building requirement `missing@3`.
  The schema still requires a mapped region and at least one region.
- Git could not create the worktree's `index.lock` (permission denied).
  The final changes and this report are in the worktree.

## Review

Reviewer (Claude), attempt 1, 2026-12-09: **request changes** (last
round, small). Rebased on main (T019, T020, T022 merged; conflicts in
`index.js`, `router.spec.js` and the systems fixtures resolved by the
reviewer). pc-gamer: npm test 84/84, e2e 71/71, validate-content clean.
critic-data approves; critic-ui requests changes. Fix:

1. **Blocking - lost coverage:** add a third fixture region with
   `map: null`; assert the heading "<name> (no map)", the text "No battle
   map yet." and no "Comment on <name> map" button.
2. e2e or unit case for a world with `regions: []` ("No regions yet.").
3. Migration test: a comment on `maps.5` (past the end) becomes
   `unresolved: true` with `legacy` equal to its target.
4. e2e: an unresolved reference comment that matches a reference button
   shows "Comment target unresolved.".
5. `hub/server/world-route.js`: a malformed neutral JSON is skipped and
   reported, not a 500 for the whole list; warn when the file `id`
   differs from its folder.

Neutral comment targets go to T031 (already recorded there).

Reviewer (Claude), attempt 2, 2026-12-09: **approve**. pc-gamer: npm test
85/85, e2e 74/74 x3, validate-content clean. critic-ui and critic-data
approve (items 1-5 fixed). Schema vs `map: null` and neutral record
checks moved to T031.
