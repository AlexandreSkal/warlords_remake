---
id: T081
title: Play WBC2 from a script to observe its rules
status: done
implementer: codex       # started by Claude, handed over 2026-12-15
reviewer: codex
branch: claude/T081-play-wbc2
depends_on: []
area: [infra, docs]
scope: [reverse-engineering/**, tasks/T081-play-wbc2.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-data, critic-security]
max_attempts: 4
attempts: 3
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

An agent can start WBC2, send mouse and keyboard input, take screenshots and
write down what the game does, without touching the owner's desktop, install
or saves.

## Requirements

1. Run the project copy in a headless gamescope with its own Wine prefix.
2. No prefix folder may link to the owner's home.
3. Input only ever goes to the private display.
4. Stop only the processes this tool started.
5. Record the observed rules in `reverse-engineering/notes/gameplay.md`,
   separating observation, manual and inference.

## Acceptance checks

- [x] Unit tests for command parsing, prefix isolation and the display check.
- [x] A skirmish is played from the script, with mines, conversion and workers observed.

## Implementer report

Handoff, 2026-12-15. Continue on the existing branch and worktree.

Done: `scripts/play_wbc2.py` (`start`, `do`, `stop`), its four passing unit
tests, and `notes/gameplay.md`. Two skirmishes were played with it. The game is
stopped.

Left:

1. Mention the tool and the note in `reverse-engineering/README.md`, and the
   tool in `AGENTS.md`. After `start`, the intro still plays: send Escape twice.
2. Review, merge, update `PROGRESS.md`, push.

Codex verified the inherited script, tests and gameplay notes and added tool documentation to AGENTS.md and reverse-engineering/README.md. No behavior changes. python -m unittest ran 27 tests, OK (skipped=8). Manual evidence comes from the two recorded skirmishes.

## Review

### Reviewer (Codex) 1

1. play_wbc2.py:65–70 must isolate the whole prefix without traversing symbolic user directories, including drive mappings.
2. play_wbc2.py:73–79,149–150 must bind input to a live private display.
3. play_wbc2.py:89–95,133–139 must verify process identity and group before stopping.

Label the worker income estimate as inference.

Codex revision 1. test_play_wbc2.py first failed on a modified external link
and an attempted connection using stale display metadata. play_wbc2.py now
isolates links and a game copy, verifies the live process and X socket peer,
and signals the verified leader via pidfd. gameplay.md labels the worker
estimate as inference. 29 tests OK (8 skipped). On pc-gamer a fresh prefix
opened the game, Escape twice and a screenshot succeeded, and the process
session was empty two seconds after stop.

### Reviewer (Codex) 2

1. play_wbc2.py:107–115,167–177. Verify the launcher command and private prefix before trusting gamescope.pid.
2. play_wbc2.py:70–73,132–135. Reject symlink ancestors of the play workspace before any filesystem changes.

Optional: test a foreign X session and refusal to stop a foreign process, and document both Escape keys.

Codex revision 2. test_play_wbc2.py first failed because a redirected
workspace was accepted and a foreign launch command returned PID 123.
play_wbc2.py now validates the workspace, exact command and private working
directory. Also tested a foreign socket session. 32 tests OK (8 skipped).
Repeated start, two Escape keys, capture and stop successfully.

### Reviewer (Codex) 3

1. reverse-engineering/scripts/play_wbc2.py:138–141,151,165,169,264–266. Reject hard-linked output files or replace them atomically to avoid overwriting unrelated data.
2. reverse-engineering/scripts/play_wbc2.py:73. Abort on unreadable prefix directories instead of silently skipping them in os.walk.

Blocked after exceeding two revision attempts. Optional follow-up: wait for process exit before removing session metadata.

### Owner decision, 2026-12-16

One more attempt allowed (`max_attempts: 4`), limited to the two findings of
review 3. `todo` keeps it behind T082; continue on this branch and worktree.

### Codex revision 3

In reverse-engineering/scripts/test_play_wbc2.py the screenshot test failed
with RuntimeError not raised and the inaccessible directory test failed with
PermissionError not raised. In play_wbc2.py the launcher and screenshot writer
now reject hard-linked outputs. Prefix traversal propagates scan errors and
prunes removed drive links. A new prefix is created before scanning.
Python unittest ran 34 tests, OK (8 skipped).

### Reviewer (Codex) 4

Approved both review 3 fixes in a separate read-only run. Detached unittest ran 34 tests, OK (8 skipped). Encoding check passed.
