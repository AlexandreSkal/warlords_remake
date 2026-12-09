---
id: T020
title: Heroes and Magic pages
status: done
implementer: codex
reviewer: claude
branch: codex/T020-hub-heroes-magic
depends_on: [T018]
area: [hub]
scope: [hub/public/pages/{heroes,profession,hero-class,race-hero,ability,skill,item,magic,school,spell}.js, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0f from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Heroes (rules, professions, classes, race hero, abilities, skills, items) + Magic (rules, schools, spells). Race hero has the Model panel.

## Scope

`hub/public/pages/{heroes,profession,hero-class,race-hero,ability,skill,item,magic,school,spell}.js`, `hub/e2e/**`

## Acceptance checks (tests first)

E2E per page type. Empty states name the path and task.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Implementer report

### Changed files

- `hub/public/pages/{heroes,profession,hero-class,race-hero,ability,skill,item,magic,school,spell}.js`: progression and casting rules, linked design catalogs and details, race hero model and animation status, spell mastery and VFX, and missing-content messages.
- `hub/e2e/heroes-magic.spec.js` and `hub/e2e/router.spec.js`: exercise all ten page types at 360 × 640 and retain checks for empty routes. Small synthetic fixtures live under `hub/e2e/fixtures/content/{heroes,magic,races/rangers,systems}/`.
- `hub/server/hero-magic.js`: load the hero and magic catalogs and serve race-local model assets. `hub/server/index.js` registers it with one import and one dispatch line in the WIP commit. The reviewer can resolve overlap with other tasks at merge time.

### Failing test output

The WIP commit `c1a9c25` already contained six implemented hero routes and their tests. No failing output from that run was available. On resumption, each remaining page failed before implementing its renderer. Playwright excerpts:

```text
Magic shows casting rules and links to schools
Locator: getByRole('main').getByRole('region', { name: 'Mana', exact: true }).getByText('Regenerates at camp.')
Expected: visible
Error: element(s) not found
1 failed

School lists mastery levels and links to spells
Locator: getByRole('main').getByRole('region', { name: 'Mastery levels' }).getByText('2')
Expected: visible
Error: element(s) not found
1 failed

Spell shows its target, mastery effects, VFX and reference
Locator: getByRole('main').getByRole('region', { name: 'Target', exact: true }).getByText('Allied unit')
Expected: visible
Error: element(s) not found
1 failed

Race hero shows base stats, race abilities and model animation status
Locator: getByRole('main').getByRole('heading', { name: 'Ranger Champion', level: 1 })
Expected: visible
Error: element(s) not found
1 failed
```

### Passing test output

```text
npm test
tests 68
pass 66
fail 0
skipped 2

npm run test:e2e -- --workers=4
51 passed
1 skipped

npm run validate-content
{"errors":[],"warnings":[],"validatedFiles":10}
```

Playwright used the local Chromium headless shell (`PLAYWRIGHT_BROWSERS_PATH=0`). Windows file symlink permissions account for the skips. An additional validation run against the shared e2e fixture tree identified two existing fixture issues in `races/rangers/units/scout/unit.json#stats.armor.fire` and `world/world.json#regions.1.map`.

### Blockers and open questions

- T022 owns the spell calculation model. The spell page displays the structured mastery values saved in the design record. T023 owns the hero-versus-army calculation, which the class page links to.
- The shared feedback and history endpoints support a narrower set of design records. Race heroes use the existing feedback endpoint. Comments for the new hero and magic catalog records and change history for the new detail pages require shared server support.
- Git could not create `warlords/.git/worktrees/warlords-T020/index.lock` in the Windows sandbox (`Permission denied`). The resumed changes and this report are in the worktree.

Reviewer (Claude), 2026-12-09: **approve**. pc-gamer: npm test 69/69, e2e
56/56 x2, validate-content clean, no assertion removed. critic-ui and
critic-gameplay approve. Follow-ups: comments on hero and magic pages to
T031; Changes history on detail pages to T026; data fields to T032.
