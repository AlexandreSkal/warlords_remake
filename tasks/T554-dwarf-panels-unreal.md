---
id: T554
title: The match in Unreal shows the panel backgrounds of the Dwarves
status: review
implementer: claude
reviewer: codex
branch: claude/T554-dwarf-panels-unreal
depends_on: [T543, T551]
area: [gameplay, art, ui]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/README.md, content/ui/**, content/art/dwarves/hud-panels/**, art/pipeline/README.md, art/concepts/ui/hud/README.md, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the match with the Dwarf panels (Hub, Game, UI, Panel backgrounds, or play a match) and approve model/assembled or say what to change
---

## Goal

The panels of a match have the backgrounds of the civilization of the player, first those of the Dwarves. The owner approved
the design `dwarves/hud-panels` `concept/character@v001` (VA02) in the chat of 2026-12-27: "aprovado, pode colocar os fundos dos Dwarves no jogo".

## Context

- Design: `content/art/dwarves/hud-panels/concept/character/v001/`; its pictures without frame or words are in
  `art/concepts/ui/hud/assets/panels/dwarves/`, its exact shades in `art/concepts/ui/hud/panels-dwarves.css`.
- The screen: `Game/Hud/` (T543), which reads the plain pictures of `content/ui/art/`.
- Owner (T551): the pictures stay darker than the words, and the numbers stand out.

## Requirements

1. A civilization has its set in `content/ui/art/panels/<race>/`. What a set does not have, and a civilization without a set, is plain.
2. Nothing moves: places, buttons and keys stay as in `content/ui/layout.json`.
3. The words are as easy to read as in the design, at 1280x720 and 1920x1080.
4. `model/assembled` of `dwarves/hud-panels` gets a version with one picture of a real match for each state, named `in-match-*`.

## Acceptance checks

- [x] A new test fails before the change and passes after it.
- [x] `build_and_test.sh Warlords.Game` passes in the worktree and in the primary checkout.
- [x] Pictures of a real match at both sizes were looked at.

## Implementer report

Built (Claude, 2026-12-27). `FWarScreenArt::Wear(race)` changes what the brushes show, on the spot, when the side of the player is
known; `SWarBacking` lays a picture behind a panel and cuts it instead of squeezing it when the panel grows. The pictures come
from `content/ui/make_panel_art.py`, with the shades of the approved CSS already on them. The hero sheet of the game is narrower
than the design (no bag), so its wall was rendered again: one king, and the gate behind the hero.

As in the design: stone, iron rim, frieze with the open tab on a gold plate, larger numbers of the hero, brown behind the faces.
Mine, not in the design: a darker wall for pause, victory and F10. The small grey letters are a little lighter everywhere.
The start menu stays plain: no side is chosen there yet.

Checked: `Hud.Screen.Panels` seen failing first, then all 181 tests of `Warlords.Game` in the worktree; matches on L_Match at
1920x1080 and 1280x720 driven by clicks and keys, pictures looked at. The tests do not cover that the screen asks for the race
of its side: the match pictures show it. No independent reviewer or critic ran.

## Review

(Reviewer and critic findings, decision.)
