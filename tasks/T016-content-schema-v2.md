---
id: T016
title: Content schema v2 and validator
status: todo
implementer: codex
reviewer: claude
branch: codex/T016-content-schema-v2
depends_on: [T002, T005, T014]   # T014 edits the parsers that give the WBC2 names
area: [hub]
scope: [hub/server/schema/**, hub/server/reference-keys.js, hub/package.json, hub/test/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-gameplay]
max_attempts: 2
attempts: 0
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
- cross-references; WBC2 name check with allowlist;
- stable reference key function.

## Scope

`hub/server/schema/**`, `hub/server/reference-keys.js`, `hub/package.json`, `hub/test/**`

## Acceptance checks (tests first)

Valid fixture passes. Each of these fails with a path: broken reference, unknown armor key, stored `tier`, reserved id, a WBC2 name not in the allowlist. Keys stay stable when rows are reordered; digit-only keys are rejected.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions

- Q4: WBC2 names are allowed only on records with `placeholder: true`; on any other record they fail. `npm run validate-content` lists the placeholders still to rename.
- Q13: schema for shared buildings (`content/buildings/shared/<bld>/building.json`) and `race.sharedBuildings`; a reference to a missing shared building fails.
- Q6: schema for `content/world/world.json` (regions with `homeRace`, `adjacent`, `benefit`, `map`; `victory.rule`). Adjacency must be symmetric; each race has at most one home region.
