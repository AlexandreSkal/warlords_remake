---
id: T031
title: Hub polish from the T030 review
status: retired
implementer: codex
reviewer: codex
branch: codex/T031-hub-polish-2
depends_on: [T019, T020, T021, T022, T024]   # touches shared pages and components
area: [hub]
scope: [hub/public/**, hub/server/index.js, hub/server/update-hook.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Close the deferred and should-fix items from the T030 review.

## Requirements

1. Reference library links use stable keys (`/reference/units/URES`),
   not row numbers.
2. Model panel: camera presets set `aria-pressed`; the panel exposes the
   camera angle (for example `data-azimuth`), and the orbit e2e asserts
   on it instead of comparing WebGL screenshots.
3. `urls.js` gains `heroUrl`, `guideUrl`, `mapUrl`; the server sets
   `targetUrl` for every inbox target through `urls.js`, and the client
   `destination()` is removed. `home.js` uses `modelUrl`.
4. `routes.js` entries are objects `{ id, pattern, redirect? }`;
   `bootstrap.js` shows `missing()` for a redirect id that reaches the
   browser.
5. `selectUpdateBatch` skips records without a string `createdAt` (test:
   such a record does not break `/api/feedback?inbox=1`).
6. e2e for the T030 requirement-7 changes: "Back to <race>" link, hero
   class list items, stat Comment button inside its `dd`.

## Validation

`cd hub && npm test && npm run test:e2e`. Files stay UTF-8.

### From the T020 and T021 reviews

7. Feedback targets accept `heroes/**`, `magic/**` and `neutral/**`
   records; Comment buttons on the hero, magic and neutral catalog and
   detail pages; heroes page title uses `heading()`.
8. Empty states point to the content path or the task that writes the
   content, not the Hub task that built the page ("Planned in T020/T021").
9. Magic and school pages use `entityColumns` (Reference `spells`, Design
   notes `/guide/magic`); breadcrumb e2e on `/magic/<school>/spells/<id>`.
10. A missing field on an existing record names the field ("No `schools`
    in <path>"), not "Add <path>".
11. e2e for empty `/heroes` and `/magic` catalogs.

### From the T019 review

12. Building page: "Units unlocked" also lists units gated by
    `research:<id>` held at that level; research shown per item (name,
    cost, effect, link to its tech-tree node); animations shown against
    the expected set (idle, working, damaged, destroyed); "Shared" uses
    the Draft badge style; document level numbering (`#levels.N` index vs
    `?level=`).
13. Tech tree: redraw edges on zoom or `devicePixelRatio` change; empty
    states name the schema and link the WBC2 dataset.

### From the T022 review

14. System pages show each formula with a worked example (XP(n), hit
    chance as a percentage, an example hit); empty state keeps the
    content path but no task link; e2e for empty and error states and the
    WBC2 links; capitalise unknown field labels; Design notes lower the
    copied Guide headings by one level. Move `systems-route.js` out of
    `hub/server/models/` (models stay pure) and `chartPoints` into
    `progression-model.js`.

### From the T021 review

15. Schema: a draft region may have `map: null` (the page already shows
    "<name> (no map)"); decide for non-draft regions and test it.
16. `world-route.js`: a neutral file that is valid JSON but not a plain
    object is skipped with a warning; the API returns a `skipped` list and
    the neutral page shows it. "(no map)" as plain text after the region
    link.

## From the T027 review

- Search: a numeric `name` or a `regions` value that is not an array does
  not break the index.
- "N more" and the result count are announced to screen readers.
- Qualify `manual` and `items` rows with the same name (Healer, Merchant
  and Barbarian repeat today).

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Mostly polish on pages that T040 reorganises or hides (heroes, magic). Remaining items to be re-raised after T040-T045.
