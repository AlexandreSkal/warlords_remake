---
id: T099
title: Edit balance, mechanics and attributes files safely from the Hub
status: done
implementer: claude
reviewer: claude
branch: claude/T099-hub-safe-editing
depends_on: [T098]
area: [hub]
scope: [hub/server/**, hub/public/**, hub/test/**, hub/e2e/**, content/AGENTS.md, .gitignore]
validation: [unit, e2e]
critics: [critic-security, critic-data, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session, refined with the owner in Q1-Q24). The owner edits game data directly in the Hub. Agents edit the same files.
Nothing is overwritten silently. Ideas adopted from the Mr. Mak workspace
(`desktop/service/card-documents.mjs`, `card-schema.mjs`, `docs/editable-cards.md`).

## Context

- Today the Hub has no edit route; only feedback, update and comparisons POST.
- Validator: `hub/server/schema/index.js`.
- Hub edits stay uncommitted on main (owner, Q13); an agent reviews and commits.

## Requirements

1. One JSON file per item: `content/balance/units/<id>.json`,
   `content/mechanics/<id>.json`, `content/attributes/<id>.json`, each with
   `format` and `version`. Unknown fields and versions are rejected.
2. One validator shared by the server, the browser form and a CLI command for
   agents. A looser draft check lets a form show errors while typing.
3. Save route: the client sends the sha256 it read; the server answers 409 if
   the file changed, re-checks before an atomic replace, and keeps a backup in
   a gitignored folder. A failed save keeps the draft in the browser.
4. "Pending changes" page: files changed since the last commit, with a diff.
5. Mechanics carry `status: proposed | accepted | implemented | verified`.
6. `content/AGENTS.md`: re-read before editing, keep untouched fields,
   validate, write atomically. The Update prompt (`update-hook.js`) includes
   it, and a comment whose edit fails validation stays pending.
7. The LAN Hub has no sign-in: limit writes to these three folders, check the
   Host header as the existing routes do, and cap request size.

## Acceptance checks

- [x] Test: concurrent save returns 409 and leaves the file unchanged.
- [x] Test: invalid or unknown-version file is rejected by server and CLI.
- [x] Test: path outside the three folders is refused.
- [x] e2e: edit a value, see it in Pending changes.

## Implementer report

Claude, 2026-12-18, branch `claude/T099-hub-safe-editing` (5 commits).

What was built:
- `hub/public/editable.js`: formats `warlords-balance-unit`,
  `warlords-mechanic`, `warlords-attribute`, all version 1, and
  `validateEditable(path, document, { draft })`, shared by server, browser
  form and CLI. Unknown fields, formats and versions are rejected; the id
  must match the file name; mechanics carry `status`
  proposed|accepted|implemented|verified. Draft mode skips missing
  required fields only.
- CLI: `node hub/server/schema/cli.js <file>...` validates single files;
  without arguments it checks the whole folder, which now includes the
  three folders.
- `hub/server/content-files.js`: `GET /api/content-files?folder=`,
  `GET /api/content-file?path=` (document + sha256 + errors) and
  `POST /api/content-file {path, sha256|null, document}`. 409 on sha
  mismatch, per-file queue, re-check right before the atomic rename (or
  `link()` for a new file), backup to gitignored `hub/backups/` (newest
  1,000 kept), 256 KiB cap, only the three folders, symlinks refused.
  The global Host check covers it.
- Pending changes: `GET /api/pending-changes` (git status + diff vs HEAD for
  `content/`, `feedback/` skipped, 64 KiB per diff, 300 files, links not
  followed) and the page `/production/changes` under Studio.
- Generic form `/edit/<folder>/<id>` built from the format; Balance,
  Mechanics (new "Catalog" panel) and Attributes list their files and link
  to it. A failed save keeps the draft; a 409 offers "Load latest version".
- `content/AGENTS.md` with the editing rules. Update sends it inside
  `<content_editing_rules>`, lets Codex write `balance/`, `mechanics/`,
  `attributes/`, and after the run sets a comment marked done back to
  pending when its editable file fails validation (noted in the run log).
  Comments can target editable files and fields.

Changed files: `.gitignore`, `content/AGENTS.md`, `hub/README.md`,
`hub/public/{editable.js,routes.js,index.html,style.css,icons/changes.svg}`,
`hub/public/components/{edit-form.js,content-files.js}`,
`hub/public/pages/{edit-record.js,pending-changes.js,balance.js,mechanics.js,attributes.js}`,
`hub/server/{content-files.js,pending-changes.js,index.js,update-hook.js}`,
`hub/server/schema/{cli.js,read-content.js}`,
`hub/test/{editable-content,editable-cli,content-save,pending-changes}.test.js`,
`hub/test/{host-check,nav-icons,router,update-hook}.test.js`,
`hub/e2e/{content-editing.spec.js,hub-fixture.js,fixtures-editable/**}`.

Test evidence (each slice red first, then green):
- `editable-content.test.js`: failed with ERR_MODULE_NOT_FOUND, then 7/7.
- `editable-cli.test.js`: 2 failures (CLI ignored file args, folders
  unrecognised), then 2/2.
- `content-save.test.js`: 7/7 failing (no route), then passing; later the
  feedback-target and backup-limit tests failed first, then passed (9/9).
- `pending-changes.test.js`: module missing, then 2/2; the symlink case
  leaked the outside file before the fix, then passed.
- `router.test.js`, `nav-icons.test.js`: failed on the new routes/icon,
  then passed. `update-hook.test.js`: 3 failing (writable list, rules in
  prompt, reopen), then 14/14 including the real Codex sandbox test.
- Final: `npm test` 142/142; `npm run test:e2e` 125/125 (3 new). One full
  e2e run had `tasks.spec.js › hide symlinked tasks` fail once; it passed
  alone and in three later full runs (looks flaky, unrelated).

Decisions for the owner / reviewer:
- Edit URL is `/edit/<folder>/<id>` so mechanic files never collide with
  `/mechanics/combat|economy|progression`; T100 can embed `editForm(path)`
  in richer pages.
- Formats are a first version (balance unit fields follow
  `units-merged.json`: hits, combat, damage, speed, range, view,
  setupPoints, five armors, four costs, damageType, rules with mechanic id
  and params). T100 adds the catalog cross-check for rule ids.
- Pending changes skips `content/feedback/` (the Feedback inbox shows it).
- The form only edits existing list/map entries; adding rules or
  parameters is left to T100.
- Codex cannot run the validator inside its sandbox (hub/ is not visible);
  the Hub validates after the run instead.
- Blockers: none.

## Review

Claude coordinator review: unit 142/142 and e2e 125/125 rerun on pc-gamer; save path checks read. Merged. No independent reviewer ran.
