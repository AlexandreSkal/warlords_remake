---
id: T011
title: Task board in the Hub
status: review
implementer: codex
reviewer: claude
branch: codex/T011-hub-task-board
depends_on: [T002]   # T002 edits hub/public/app.js; runs before T005
area: [hub]
scope: [hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/README.md]
validation: [unit]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

The owner sees every task in `tasks/` in the Hub. What needs the owner or is
moving sits on top; closed tasks are collapsed below and only shown on
request, so they take no space.

## Decisions (owner, 2026-12-08)

Categories, derived from each task file's front matter:

| Category | Rule | Position |
|---|---|---|
| Todo by user | `waiting_on: owner`, or `status: review` with `needs_owner_approval: true` | Top, first group |
| Working | `status: in-progress` or `review` (not owner-gated) | Top, second |
| Open | `status: todo`, `changes`, or `blocked` not waiting on the owner | Top, third |
| Closed | `status: done` | Bottom, collapsed, header shows count |

Read-only board: status changes happen in the task files.

## Context

- Task files: YAML-like front matter between `---` lines, then Markdown.
  Fields in `tasks/TEMPLATE.md`; older files may miss optional fields.
  Inline comments after `#` in front matter must be ignored.
- `TEMPLATE.md` is not a task. Only `T<digits>-<slug>.md` files count.
- New fields: `waiting_on` (`owner` or empty) and `owner_action` (text:
  what the owner must do).
- No Markdown renderer yet: show the task body as preformatted, escaped
  text. T005 will switch it to rendered Markdown.

## Requirements

1. `GET /api/tasks` returns tasks with id, title, status, category,
   implementer, depends_on, owner_action, sorted by category order then id.
   `GET /api/tasks/<id>` returns front matter and the raw body.
   Ids are validated (`T\d+`); nothing outside `tasks/` is readable.
2. Route `/tasks` and `/tasks/<id>` with a nav entry "Tasks".
3. Top section: groups Todo by user, Working, Open, each with a count;
   owner tasks show `owner_action` prominently. Empty groups show a short
   empty state.
4. Closed group below, collapsed by default (`<details>`), header with
   count; open/closed state remembered in `localStorage` (wrapped in
   try/catch, works without it).
5. Task detail: front matter fields as a small table plus escaped body.
6. Parser tolerates missing fields and malformed files (listed with an
   error badge, not a crash).

## Acceptance checks

- [x] Tests first and failing: category rules (each row of the table),
      ordering, comment stripping in front matter, TEMPLATE ignored,
      malformed file reported, id validation / traversal rejected,
      body escaped.
- [x] `npm test` passes.
- [ ] Reviewer on pc-gamer: T009 shows under Todo by user with its action;
      done tasks hidden until Closed is expanded.
- [ ] T008 adds a Playwright test for the board.

## Implementer report

- `hub/server/files.js` reads task files and derives their categories.
  `hub/server/index.js` serves the read-only API and renders the task pages
  in the shared Hub shell.
- `hub/public/index.html`, `hub/public/app.js`, and `hub/public/style.css`
  add navigation, remember the Closed group state, and style the board.
  `hub/README.md` documents the routes and supported front matter.
- `hub/test/tasks.test.js` exercises the public HTTP routes using the ten
  small Markdown fixtures in `hub/test/fixtures/tasks/`.

Failing runs from `node --test test/tasks.test.js` before each change (excerpts):

```text
✖ tasks are listed by category then id, with malformed files visible (102.386ms)
ℹ tests 1
ℹ pass 0
ℹ fail 1
✖ failing tests:
  AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
  404 !== 200

✔ tasks are listed by category then id, with malformed files visible (110.9623ms)
✖ a task id resolves only to a task file and returns the raw body (5.1043ms)
ℹ tests 2
ℹ pass 1
ℹ fail 1
✖ failing tests:
  AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
  404 !== 200

✔ tasks are listed by category then id, with malformed files visible (112.9996ms)
✔ a task id resolves only to a task file and returns the raw body (11.9233ms)
✖ the board exposes owner actions and collapses closed tasks, with escaped task details (3.7361ms)
ℹ tests 3
ℹ pass 2
ℹ fail 1
✖ failing tests:
  AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
  404 !== 200
```

Passing run from `npm.cmd test` in `hub/` (excerpts):

```text
> warlords-hub@0.1.0 test
> node --test
✔ tasks are listed by category then id, with malformed files visible (169.7063ms)
✔ a task id resolves only to a task file and returns the raw body (12.702ms)
✔ the board exposes owner actions and collapses closed tasks, with escaped task details (12.1852ms)
ℹ tests 15
ℹ pass 15
ℹ fail 0
```

The reverse-engineering suite could not run on Windows. The command
`py -3 -B -m unittest` returned `No installed Python found!`. The sandbox
blocked the temporary Python download, and the approval request failed.

Git denied creation of the worktree's `index.lock`. All changes remain in
the worktree for the coordinator to commit. The live T009 and Closed checks
on pc-gamer and the Playwright coverage in T008 are pending.

## Review
