---
id: T026
title: Design records: vision, decisions, change history
status: changes
implementer: codex
reviewer: claude
branch: codex/T026-hub-design-records
depends_on: [T022]
area: [hub]
scope: [hub/public/pages/{vision,decisions,ability,hero-class,heroes,item,magic,profession,race-hero,school,skill,spell}.js, hub/public/style.css, hub/public/components/changes.js, hub/server/{decisions,history}.js, hub/server/index.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-security, critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0l from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

Design records: vision, decisions, open-question badges on knowledge pages, and the Changes tab (`git log --follow` run with fixed arguments and a validated path).

## Scope

`hub/public/pages/{vision,decisions}.js`, `hub/public/components/changes.js`, `hub/server/{decisions,history}.js`, `hub/server/index.js` (routes), `hub/test/**`, `hub/e2e/**`

## Acceptance checks (tests first)

A decision links to its knowledge question and the badge turns "decided". The history of a fixture repo lists commits. A path outside `content/` is rejected.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## From the T020 review

- The Changes (history) panel also appears on every hero and magic detail
  page (ten page types).

## Implementer report

### Changed files

- `hub/public/pages/vision.js` and `hub/public/pages/decisions.js` render
  Vision, the decision log and individual records. Vision uses decided
  records with IDs `vision-pillars`, `core-loop`, and `target-match-length`.
  Missing or open records show “Decision pending.”
- `hub/server/decisions.js` handles `GET /api/decisions[/<id>]` and adds
  badges to the existing knowledge detail response. Decision references
  accept existing heading anchors and numbered list questions such as
  `core-loop#question-open-questions-1` (one-based within the section).
  Update numbered references if questions are reordered.
- `hub/server/history.js` handles the existing `GET /api/changes` route.
  It accepts existing canonical Markdown or JSON paths relative to the
  content directory and runs Git with a literal pathspec. The new
  `hub/public/components/changes.js` renders the history on decision details.
- `hub/server/index.js` imports and dispatches each route with one line
  apiece. The inline history implementation and knowledge detail
  dispatch moved out of this file.
- `hub/test/design-records.test.js` and `hub/test/fixtures/design-records/`
  exercise a renamed record in a temporary Git repository and verify
  rejection of paths outside the content root.
- `hub/e2e/design-records.spec.js`, `hub/e2e/router.spec.js`, and the
  `patrol-radius.md`, `target-match-length.md`, and `knowledge/core-loop.md`
  fixtures cover decision links, question badges, Vision and phone widths.

### Failing runs before implementation

```text
playwright test design-records --timeout=8000
1 failed
Error: locator.click: Test timeout of 8000ms exceeded.
waiting for getByRole('main').getByRole('link', { name: 'Patrol radius settled' })

node --test test/design-records.test.js
✖ history follows a renamed hero record and rejects paths outside content
404 !== 200
tests 1, pass 0, fail 1

playwright test design-records -g "vision shows"
1 failed
Locator: getByRole('main').getByRole('region', { name: 'Target match length' }).getByText('25 minutes per skirmish.')
Expected: visible
Error: element(s) not found

playwright test design-records --timeout=8000
1 failed, 2 passed
Error: locator.click: Test timeout of 8000ms exceeded.
waiting for getByRole('main').getByRole('link', { name: /How long does a skirmish last/ })
```

### Passing runs

```text
npm test
tests 86, pass 83, fail 0, cancelled 0, skipped 3

npm run test:e2e -- --workers=3
1 skipped
76 passed (1.0m)

npm run validate-content
{ "errors": [], "warnings": [], "validatedFiles": 10 }
```

The first full unit run overlapped Playwright and timed out in the
existing Update cooldown test. It passed on the separate rerun. The four
skips across both suites require Windows symlink permissions.

### Blockers and open questions

- The history API supports hero and magic record paths, but mounting the
  panel on those detail pages requires modifying their renderers outside
  the listed Scope. That acceptance item still needs those files added to
  Scope or a follow-up task.
- Git could not create the worktree's `index.lock` in the sandbox
  (`Permission denied`). Implementation and report are in the worktree.

Reviewer (Claude), attempt 1, 2026-12-09: **request changes**. Rebased on
main (T024 merged; `index.js` imports merged by the reviewer). pc-gamer:
npm test 86/86, e2e 89/89 x3, validate-content OK, encoding clean. Real
data: Knight shows Changes with two commits; `/api/changes?path=../AGENTS.md`
is 404. critic-security and critic-gameplay approve; critic-ui requests
changes. Scope widened by the reviewer to the hero and magic detail pages
and `style.css`. Fix:

1. **Blocking - decision detail**: `decisions.js:37-54` returns before the
   record loads, so the breadcrumb says "Decisions". Await
   `/api/decisions/<id>` inside `render()` (as `guide-page.js`), return
   `missing('Decisions', '/design/decisions')` on 404, h1 is the record
   title. e2e: breadcrumb `aria-current=page` is the record title; unknown
   id shows the shared missing page.
2. **Blocking - Changes on hero and magic pages**: mount `changesPanel`
   on every hero and magic detail page (ability, hero-class, item,
   profession, race-hero, school, skill, spell and the other detail
   renderers). e2e: one hero and one spell page show the Changes region.
3. Changes is a sibling section of `main`, not inside the Record panel.
   e2e: decision detail shows "No recorded changes." in region Changes.
4. Badges: separate classes `.badge-decided` / `.badge-open` with a
   visible difference beyond text (border or pill); not `draft`. A
   heading badge is wrapped in `<p>`.
5. `history.js`: cache by path and HEAD; at most 3 git processes at a
   time, 503 when full; first path segment from an allow-list (races,
   heroes, magic, design, knowledge, world, buildings).
6. `decisions.js`: reuse `escapeText` from `files.js`; `date` must match
   `YYYY-MM-DD` (else ignored); `encodeURIComponent` on the client id.
7. e2e: the question link focuses the question; the log shows the date
   as `<time>`.

Later (T035): question anchors by text plus a `validate-content` check
that each `knowledge:` reference resolves; typed balance values in
decision front matter (`values`/`band`); `superseded_by`; `affects`
linked to entity pages and checked to exist.
