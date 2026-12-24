---
id: T171
title: Three concept options for the Dwarf Citadel, level 1
status: review
implementer: claude
reviewer: claude
branch: claude/T171-dwarf-citadel-concept
depends_on: []
area: [art]
scope: [content/art/dwarves/citadel/**, art/concepts/dwarves/citadel/**, art/pipeline/styles/dwarves.md, AGENTS.md, PROGRESS.md, tasks/T171-dwarf-citadel-concept.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one option (or ask for a mix) in the Hub at /production/art/dwarves/citadel.
---

## Goal

Owner request (2026-12-23): start the art of the Dwarf main base, the Citadel,
level 1, fully inspired by WBC2. Three options first, concept only. Bases have
levels and the structure changes with them. The base must look bigger than the
units but never fill the screen.

## Context

- WBC2 Citadel 1 to 5: codes BKD0 to BKD4, 8x8 tiles, decoded with
  `reverse-engineering/scripts/rle_sprite.py`. Round tapering body, team-colour
  ring on the roof, two side towers and a gate tower with iron domes. The body
  never changes: level 2 adds four corner towers with bridges, 3 raises the
  side towers, 4 adds a central dome, 5 makes it a tall central tower.
- Test scene in Unreal (T143): 40 m of ground across the screen; the castle
  whose size the owner likes takes about 41 % of the width.

## Requirements

1. A scale guide from the real game camera with 1.40 m dwarves.
2. `concept/option-a`, `-b`, `-c`, each `sheet.png` and `in-game.png`.

## Acceptance checks

- [x] Each option in the main Hub, status review, honest verdict.
- [x] Building about one third of the screen width in every in-game picture.
- [ ] Owner picks one.

## Implementer report

- Scale guide: `art/concepts/dwarves/citadel/scale/blockout.py`, blocks seen
  by the Unreal camera (pitch 38, FOV 54, 40 m across). Level 1 is about 14 m
  wide and 6.5 m high to the roof ring, ten by four and a half dwarves, one
  third of the screen. Level 5 on the same body takes about 43 % of the width (guide-level-5),
  close to the test castle; its top is cut there only by where it stands.
- Options by `codex exec`, one run each; prompt in `option-prompt.txt` plus
  the text of each option in the manifest. Widths in the game pictures: A 36 %,
  B 28 %, C 30 %. A has dwarves about a fifth too big.
- Opinion: B. It looks heavy and made by masons, and its cloth ties it to the
  units. A is the most faithful to WBC2.
- The Hub shows the ten unit steps on this page. They do not fit a building
  (no T-pose, rig or walk) and are left unmarked; buildings need their own
  steps before the 3D. T167 is editing those Hub files, so not changed here.
- Next: owner picks; then `concept/character` with the full detail. Levels 2
  to 5 come from the chosen level 1, as `concept/character-t2` to `-t5`.

## Review

Self-review by Claude; no independent reviewer ran.
