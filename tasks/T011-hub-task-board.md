---
id: T011
title: Task board in the Hub
status: todo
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

- [ ] Tests first and failing: category rules (each row of the table),
      ordering, comment stripping in front matter, TEMPLATE ignored,
      malformed file reported, id validation / traversal rejected,
      body escaped.
- [ ] `npm test` passes.
- [ ] Reviewer on pc-gamer: T009 shows under Todo by user with its action;
      done tasks hidden until Closed is expanded.
- [ ] T008 adds a Playwright test for the board.

## Implementer report

## Review
