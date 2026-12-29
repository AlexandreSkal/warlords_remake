---
id: T615
title: The Dwarf Lord lifts and swings his poleaxe while he converts
status: review
implementer: claude
reviewer: claude
branch: claude/T615-dwarf-lord-convert
depends_on: [T219, T608]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, content/art/unreal-units.json, content/mechanics-map/economy.json, art/models/dwarves/dwarf-lord/animation/**, unreal/units/dwarf-lord.json, tasks/T615-dwarf-lord-convert.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/convert v001 (VA01) of the Dwarf Lord in the Hub and accept it or say what to change.
---

## Goal

Owner, in chat (2026-12-28): make the converting animation of the Dwarf Lord.

## Context

- WBC2 sheet `ADGXc.RLE`: 32 frames, one direction, facing the player. The game plays the clip `Convert` since T608.

## Acceptance checks

- [x] `animation/convert` of the Dwarf Lord in the Hub, in review, checked by `verify.py`
- [x] He plays it in the match while he converts and stops with a new order

## Implementer report

- `animation/convert` v001 (VA01), loop of 72 frames, after the 32 frames of WBC2; film beside the original in the Hub.
  `verify.py` passes on all eight clips and their FBX: the poleaxe crosses nothing, the right hand stays on the haft.
- In a match without a window, beside a rival brewery: Ctrl+C, he turns to the player and swings the poleaxe while the
  percentage goes up; a right click, he walks off with it in both hands.
- Tests: Hub 369 pass, `Warlords.Game.Economy.Convert*` pass. No C++ changed. The unit audit only changed its date.
- The axe head turns less than in WBC2, where it is seen edge-on to his right, so that the blades stay in sight.

## Review

Self-review by Claude; no independent reviewer ran.
