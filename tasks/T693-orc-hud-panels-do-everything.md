---
id: T693
title: "Orcs: panel backgrounds (hud-panels), do everything up to the Unreal game"
status: review
implementer: claude
reviewer: codex
branch: claude/T693-orc-hud-panels-do-everything
depends_on: [T551, T554, T665]
area: [art, ui, gameplay]
scope: [content/art/orcs/hud-panels/**, art/concepts/ui/hud/**, content/ui/make_panel_art.py, content/ui/art/panels/orcs/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: "See the panels of the Orcs in a match (`model/assembled` v002, /game/ui) and mark the step Check in the game"
---

## Goal

The panels of a match have the backgrounds of the Orcs. "Do everything" of the Hub (owner, 2026-12-30): options, design and Unreal in
one chat, the `art-reviewer` in the place of the owner, only for `orcs/hud-panels`.

## Requirements

1. Three options with motifs of the Orcs, told apart from Dwarves (sun in a stone gate) and Humans (lion) at once.
2. Places, sizes and words stay those of `ui/match-hud`. The pictures are faded and darker than the words.
3. No blue: a panel does not know the colour of its player (T607).
4. In the game a player of the Orcs sees them; tests first; words easy to read at 1280x720 and 1920x1080.
5. `model/assembled` with one picture of a real match for each state, `in-match-*`.

## Acceptance checks

- [x] A test fails before the change and passes after it.
- [ ] `build_and_test.sh Warlords.Game` passes in the worktree and in the primary checkout: 270 of 271, `Hud.Screen.Upgrade` still to run.
- [x] Pictures of a real match at both sizes looked at and reviewed.

## Progress

- Drawn by `relief_orcs.py` (scenes `orcs-sun`, `orcs-skull`, `orcs-palisade` of `relief.py`) from the pictures and skulls of the building kit.
  The ox skull before it is made light: `~/Projects/warlords-media/art/orcs/hud-panels/work/ox-skull-high.npz`.

- Stages by the `art-reviewer`: options pass (A, the black sun on hide), design pass (`concept/character@v001`), Unreal `model/assembled@v001`
  refused (white leftovers and holes in the cut of the hero), `v002` pass.

## Implementer report

- `make_panel_art.py orcs` makes the 23 pictures of `content/ui/art/panels/orcs/`; those of the other races came out the same.
  `FWarScreenArt::Wear` finds them by race; the only change there is the Orc Hero. The design is 15% darker in the game, under the words.
- For the pictures: `bring` of `War.Hud` starts from a Kobold, and `MATCH_RES` of `play_match.sh` sets the size of the screen.
- Tests: `Hud.Screen.Panels` failed before the change and passes after it. In the worktree 270 tests of `Warlords.Game` pass;
  the same 270 pass in the primary checkout after the merge, run in ten batches. `Hud.Screen.Upgrade` did not run in either:
  it needs 22 GB and an hour of waiting never had them. `Hud.Screen.PalaceUpgrade` took 17 GB, more than the 12 of `unreal-tests`. Pictures of a match at 1920x1080 and 1280x720 looked at.
- Left as they are: a hairline of pale rim under one boot and at the pole, seen only enlarged; long words ("23 piercing") cross the sun.
- Open: the step `game`, where the owner sees it in a match.

## Review
