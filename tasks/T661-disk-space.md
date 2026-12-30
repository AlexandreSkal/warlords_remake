---
id: T661
title: Less disk, light worktrees and a daily backup of the media
status: done
implementer: claude
reviewer: claude
branch: claude/T661-disk-space
depends_on: [T660]
area: [infra]
scope: [agents/**, AGENTS.md, PROGRESS.md, art/models/common/walls/README.md, art/models/dwarves/college/README.md, tasks/T661-disk-space.md]
validation: [unit, manual]
critics: [critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-30): keep only what is really needed, so that no model has to be made again; stop making copies of the
whole project; copy the media to the other disk and update it once a day.

## Decisions

- Worktrees clone the files of the primary checkout (btrfs reflink). Git checks each by content, so a wrong clone is written again.
- The copy keeps what was replaced or deleted (`changed/`) and refuses to run when half of the media is gone.
- Before the old scratch folders went, everything in them but renders, films and logs was kept (11.7 GB, 7,196 files).
- Worktrees in review were removed because the owner asked (`--review`); their branches stay.
- Kept: T616, T617, T647, T655 (open work), T656 (its chat was active), `warlords-play`.

## Acceptance checks

- [x] A worktree of the real repository: clean, all files, 25 MB on the disk, 27 seconds.
- [x] A change in a worktree never reaches the primary checkout, nor open work of the primary the worktree.
- [x] First copy compared byte by byte with the media.
- [x] The timer is installed and its service ran once.

## Implementer report

`add-worktree.sh`, `backup-media.sh`, `finish-task.py --review` and their tests: each test failed before its script existed.
47 tests, 46 pass, one skipped (sharing in memory, which does not exist).

## Review

Self-review, no independent reviewer ran.
