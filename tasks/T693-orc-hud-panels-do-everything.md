---
id: T693
title: "Orcs: panel backgrounds (hud-panels), do everything up to the Unreal game"
status: in-progress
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
waiting_on:
owner_action:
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

- [ ] A test fails before the change and passes after it.
- [ ] `build_and_test.sh Warlords.Game` passes in the worktree and in the primary checkout.
- [ ] Pictures of a real match at both sizes looked at and reviewed.

## Progress

- Drawn by `relief_orcs.py` (scenes `orcs-sun`, `orcs-skull`, `orcs-palisade` of `relief.py`) from the pictures and skulls of the building kit.
  The ox skull before it is made light: `~/Projects/warlords-media/art/orcs/hud-panels/work/ox-skull-high.npz`.

## Implementer report

## Review
