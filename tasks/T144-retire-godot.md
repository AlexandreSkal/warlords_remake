---
id: T144
title: Remove the Godot prototype, keeping its gameplay as reference
status: blocked
implementer: claude
reviewer: claude
branch: claude/T144-retire-godot
depends_on: [T143]
area: [infra, docs, hub]
scope: [game/**, bridge/**, AGENTS.md, PROGRESS.md, .gitignore, hub/**, simulation/README.md, content/knowledge/**, content/ui/**, tasks/T144-retire-godot.md]
validation: [unit, e2e, manual]
critics: [critic-architecture, game-critic]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say when the Godot mechanics are in Unreal; only then remove it
---

## Goal

Owner decision (2026-12-23): Warlords moves to Unreal and Godot is not
continued. Remove everything Godot-only. The gameplay may be rebuilt in
Unreal, so it stays available as reference.

Owner (2026-12-24): wait until the mechanics have been moved to Unreal; only
then remove Godot. Do not start before the owner says so.

## Requirements

1. Before deleting, tag the last commit with Godot (`godot-final`), push
   the tag and name it in `AGENTS.md`.
2. Write a short list of the gameplay the prototype has (controls, orders,
   economy, hotkeys, HUD, fog, day/night, elevation) with the file in the
   tag that shows each one, for the Unreal work.
3. Remove `game/` and `bridge/`, and the Godot parts of `.gitignore`,
   `AGENTS.md` (structure, build and verify steps, the economy_test rule)
   and the docs.
4. Keep `simulation/` (engine-independent C++20) and `content/` (balance,
   mechanics, attributes, UI layout): neither depends on Godot.
5. Hub pages that read the prototype (Game UI, layout) keep working from
   `content/` or are removed with their tests.
6. List tools outside the repository (Godot binary, godot-cpp, scons venv
   in `~/.local/opt/warlords`) for the owner; do not delete them.

## Acceptance checks

- [ ] `git show godot-final:game/README.md` works from the remote tag.
- [ ] No live reference to Godot outside history, task files and notes.
- [ ] `make -C simulation test`, Hub unit and e2e tests pass.
