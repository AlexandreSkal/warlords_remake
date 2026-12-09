---
id: T022
title: Systems pages and model functions
status: done
implementer: codex
reviewer: claude
branch: codex/T022-hub-systems-models
depends_on: [T018]
area: [hub]
scope: [hub/server/models/**, hub/public/pages/{systems,system}.js, hub/public/components/design-notes.js, hub/server/files.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0h from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Systems pages + **model functions** `combat-model.js`, `progression-model.js`, `spell-model.js` + knowledge `sections` links. Claude adds `sections` to `content/knowledge/*.md` in its own commit.

## Scope

`hub/server/models/**`, `hub/public/pages/{systems,system}.js`, `hub/public/components/design-notes.js`, `hub/server/files.js` (knowledge field), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

Combat model: fixed fixtures (armor curve, min damage, tag bonus ×3, hit chance) give the expected numbers. XP curve: known points. Each system page renders its fields.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Implementer report

### Changed files

- `hub/public/pages/{systems,system}.js` and
  `hub/server/models/{systems-route,combat-model,progression-model,spell-model}.js` implement the Systems pages, rule loading, combat, XP thresholds and spell power. The route registration inherited from the WIP adds one import and one dispatch line to `hub/server/index.js`.
- `hub/server/files.js` exposes optional Guide `sections` metadata.
  `hub/public/components/design-notes.js` matches canonical paths such as
  `sections: [/systems/combat]` and embeds the Summary and Open questions from sanitized Guide content. Each system also includes its corresponding existing Guide article by ID while the metadata is being added.
- `hub/test/{combat-model,progression-model,spell-model,systems-knowledge}.test.js` cover the model results and Guide metadata.
- `hub/e2e/{router,systems}.spec.js` check the routes, fields, Guide excerpts, WBC2 panel and 360 × 640 viewport. Small fixtures live in
  `hub/e2e/fixtures/content/systems/{combat,economy,progression}.json`,
  `hub/e2e/fixtures/content/knowledge/combat-positioning.md` and
  `hub/e2e/fixtures/reference/combat.json`.

### Failing runs

```text
node --test test/systems-knowledge.test.js
✖ the Guide index exposes declared system links alongside existing articles
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal
+ undefined
- ['/systems/combat']
tests 1, pass 0, fail 1

npm run test:e2e -- systems.spec.js -g "embeds its Guide" --workers=1
✖ combat embeds its Guide summary and open questions and links to the article
Locator: getByRole('main').getByRole('region', { name: 'Design notes' }).getByRole('link', { name: 'Units and combat' })
Expected: "/guide/units-combat"
Error: element(s) not found
1 failed
```

The WIP did not contain the original model test output. Running those
three test files in a temporary copy with the model modules absent
reproduced `ERR_MODULE_NOT_FOUND` for `combat-model.js`,
`progression-model.js` and `spell-model.js` (3 failed).

### Passing runs

```text
npm test                        71 passed, 0 failed, 2 skipped
npm run test:e2e -- --workers=4   49 passed, 0 failed, 1 skipped
npm run validate-content         10 files, errors: [], warnings: []
```

The existing symlink checks were skipped on Windows. The e2e suite used
Playwright Chromium and synthetic fixtures. `git diff`, `git diff --check`
and a strict UTF-8 check of the task changes found no character substitutions.

### Blockers and review notes

- Git staging failed because sandbox permissions denied creation of
  `.git/worktrees/warlords-T022/index.lock`. The resumed implementation
  and this report are in the worktree. The earlier WIP is commit
  `0b87612`.
- T020 merged into `main` during this run. Its progression fixture and
  router spec overlap T022. During integration, reconcile the progression
  fixture with both suites and retain both route changes in the server.
- The reviewer can verify with extracted WBC2 data on pc-gamer and add
  `sections` to the real Guide articles in the separate content commit.
  The effective damage matrix belongs to T023.

Reviewer (Claude), 2026-12-09: **approve**. Rebased on main; conflicts
with T020 resolved (both routes kept in `index.js`; progression fixture
merged: levelCap 12, xpCurve base 100 growth 50, deathRule "Return to the
keep"; systems e2e expects 12). pc-gamer: npm test 83/83, e2e 68/68 x3,
validate-content clean. critic-gameplay, critic-architecture and
critic-ui approve; formulas checked by hand. Model follow-ups moved to
T023 (prerequisites); page polish to T031. The `sections` front matter on
`content/knowledge/*.md` is still Claude's own commit.
