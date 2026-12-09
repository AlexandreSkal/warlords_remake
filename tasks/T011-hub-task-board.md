---
id: T011
title: Task board in the Hub
status: done
implementer: codex
reviewer: claude
branch: codex/T011-hub-task-board
depends_on: [T002]   # T002 edits hub/public/app.js; runs before T005
area: [hub]
scope: [hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/README.md]
validation: [unit]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 1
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

### Changes round (attempt 1)

- `hub/server/files.js` isolates read and parse failures per task, skips vanished
  files, and enforces a 256 KiB limit even if the file grows during a read.
  It checks the open handle with `fstat` and uses `O_NOFOLLOW` where available.
  On Windows it compares the handle's identity with the regular file inspected
  by `lstat` before opening. The front-matter regex runs only when the file
  starts with the delimiter, with an optional BOM.
- `hub/server/index.js` renders task errors in the Hub shell, keeps filesystem
  paths out of HTTP errors, and sets `nosniff` on JSON responses. It also adds
  task page titles and owner action labels, uses the Hub's missing-page style,
  and omits empty status labels. The owner approval fallback is supplied by
  `hub/server/files.js`.
- `hub/public/app.js` adds the Tasks card to the home page.
  `hub/test/tasks.test.js` tests the HTTP responses using the existing committed
  fixtures, a generated oversized file, and deterministic filesystem failures.

Failing runs before the fixes (excerpts from `node --test hub/test/tasks.test.js`
and runs filtered by test name):

```text
✖ an oversized task gets a badge on the board and in its detail
  + 'Missing or unclosed front matter'
  - 'Task file too large'
✖ unreadable tasks get a badge and tasks that vanish during the read are skipped
  500 !== 200
✖ task directory failures render inside the Hub and filesystem paths stay private
  The input did not match the regular expression /^text\/html/.
  'application/json; charset=utf-8'
✖ a task replaced between enumeration and open is inaccessible
  200 !== 404
✖ the board exposes owner actions and collapses closed tasks, with escaped task details
  The input did not match the regular expression /Your action: Confirm #2 &amp; continue/.
✖ JSON task responses disable MIME sniffing
  null !== 'nosniff'
```

Passing full suites on Windows:

```text
> npm.cmd test (hub/)
ℹ tests 21
ℹ pass 20
ℹ fail 0
ℹ skipped 1

> Python 3 from GIMP, -B -m unittest (reverse-engineering/scripts/)
Ran 13 tests in 1.295s
OK (skipped=7)
```

The Windows session denied file symlink creation, so the real `T098-link.md`
test was skipped locally. The file replacement test and double-encoded ID
check passed. The extractor skips are for unavailable game or extracted data.
The home card and regex guard were checked in source. Browser coverage remains
in T008. Git could not create the worktree's `index.lock` (permission denied),
so the product changes and this report remain in the worktree for the
coordinator to commit.

## Review

Reviewer (Claude), attempt 1, 2026-12-09: **request changes** (small).

Checks on pc-gamer: `npm test` 15/15; real tasks grouped correctly
(T009 Todo by user with its action, done tasks under Closed); traversal
`..%2FAGENTS` -> 404; screenshot of `/tasks` looks right.
critic-ui and critic-security: approve with changes. Fix before merge:

1. Per-file failure handling (UI 1, Security 1-2): `readTask` treats
   ENOENT as missing (skip in the list, 404 for detail); any other read
   or parse error becomes a per-file error badge, never a board-wide 500.
   Size limit ~256 KiB per task file ("Task file too large"). The global
   handler never echoes `error.message` for errors with `error.code`
   (no absolute paths to the LAN). `/tasks` and `/tasks/<id>` render
   errors inside the Hub layout. Tests: unreadable file, vanished file,
   oversized file.
2. Open task files with `O_NOFOLLOW` + `fstat`, require `isFile()` and
   the size limit (Security 3); test a symlink `T098-link.md` -> 404 and
   absent from the list, and a double-encoded id
   `..%252F..%252Fpackage.json` -> 404 (Security 4).
3. Cheap UI fixes in the same files: label owner actions
   `Your action: ...`, fallback "Review and approve" for owner-gated
   review tasks without `owner_action` (UI 2); page `<title>` per task
   (UI 3); 404 in the style of `missing()` with "All tasks" link (UI 5);
   home card for Tasks (UI 4); omit empty `<small>` (UI 9).
4. `X-Content-Type-Options: nosniff` in `json()` (Security 5); only try
   the front-matter regex when the file starts with `---` (Security 6).

Moved elsewhere: browser tests (UI 6, Security 4 cases in e2e) -> T008;
quote escaping / sanitising -> T005; policy note on task files -> done
by the coordinator in `agents/README.md`.

Reviewer (Claude), attempt 2, 2026-12-09: **approve, merged**. Hub tests
21/21 on pc-gamer (symlink test runs on Linux). Manual: symlinked task
hidden and 404, oversized task shown with an error badge, board still
200. Each critic finding of round 1 checked against the change.
