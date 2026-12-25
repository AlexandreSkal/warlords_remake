---
id: T144
title: Remove the Godot prototype, keeping its gameplay as reference
status: done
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

- [x] `git show godot-final:game/README.md` works from the remote tag.
- [x] No live reference to Godot outside history, task files and notes.
- [x] `make -C simulation test`, Hub unit and e2e tests pass.

## Owner's word (2026-12-25)

"Everything we had in Godot has been moved to Unreal, so clean up now: delete
all that is related to Godot." Not quite everything had moved; the table says
what had not. It is safe in the tag.

## What the prototype had

Read a file with `git show godot-final:<file>`; `game/README.md` tells the
player's side of all of it. To play it: check the tag out in a worktree.

| Gameplay | File in `godot-final` | In Unreal on 2026-12-25 |
|---|---|---|
| Selection, orders, Shift queue, camera | `game/main.gd`, `game/markers.gd` | yes |
| Economy, mines, conversion, placing, cards, hotkeys | `game/economy.gd`, `game/card_dialog.gd` | yes |
| HUD, messages, selection panel | `game/classic_layout.gd`, `game/messages.gd`, `game/selection_panel.gd` | yes |
| Control groups, minimap, fog of war | `game/groups.gd`, `game/minimap.gd`, `game/fog.gd` | yes |
| Start screen, menu | `game/start_screen.gd`, `game/game_menu.gd` | yes, its own |
| Settings of window and conversion ring | `game/settings.gd`, `game/settings_panel.gd` | not checked |
| Raised ground | `game/terrain.gd`, `simulation/elevation.hpp` | yes, as real terrain |
| Day and night | `game/main.gd` (`show_daylight`), `simulation/world.hpp` | no |
| Garrison in towers | `game/selection_panel.gd`, `simulation/tower_test.cpp` | no |
| Gates that open and lock | `game/economy.gd`, `simulation/gate_test.cpp` | no |
| Temples and their creatures | `game/economy.gd`, `simulation/temple_test.cpp` | no |
| Humans: base, units, mages' spells | `simulation/human_*.hpp`, `game/visuals/humans.gd` | no, Dwarves only |

## Report (2026-12-25)

- Tag `godot-final` pushed first. Removed `game/`, `bridge/` and the four
  Godot pictures of the HUD with their section and route in the Hub.
- Moved: `game/art/make_ui_art.py` to `content/ui/`, writing into
  `content/ui/art/`, which Unreal loads; eight pictures it draws came along.
- The layout lost the "Build warning" region: only the prototype had that banner.
- The owner's rule about testing by click and by key now names the Unreal tests.
- `simulation/` and `content/prototype/` stay (requirement 4), used by no game.
- History in `PROGRESS.md`, old task files and research notes still names Godot.
- Outside the repository, not deleted: `~/.local/bin/godot`;
  `Godot_v4.5.1-stable_linux.x86_64`, `godot.zip`, `godot-cpp`, `venv` (scons),
  `profile.json` and `build.log` in `~/.local/opt/warlords`;
  `~/.local/share/godot`, `~/.config/godot`. About 280 MB. `venv-terrain`,
  `voice` and `voice-convert` there are not Godot's.
