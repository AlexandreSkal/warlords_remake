---
id: T322
title: Battering Ram final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T322-battering-ram-concept
depends_on: [T320]
area: [art]
scope: [content/art/dwarves/asba/**, art/concepts/dwarves/asba/**, art/pipeline/styles/dwarves.md, tasks/T322-battering-ram-concept.md, tasks/T320-battering-ram-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the final concept of the Battering Ram (VA02) in the Hub, or ask for a change
---

## Goal

The owner picked option A, Fiel: Cabeça de Cobre (VA01, Hub button, 2026-12-25):
refine it into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- Three pictures: the front, the battle, and `sheet.png` with the machine from the
  front and rear corners, because the front hides the log, slings, shields and wheels.
- Codex ImageGen with `art/concepts/dwarves/aaeg/draw_character.sh`, one drawing each;
  `finish_character.py` makes the 2048 px and the white background. The drawings were
  1254 px (front) and 1672 px wide.
- Changed from VA01 on purpose, towards WBC2: the head is more goat than ox, with a
  heavier brow and a ragged metal beard. Nothing else.
- The rear view came with the shield halves swapped (blue belongs towards the beast
  head); `finish_character.py` turns those three faces.
- Small differences left: the front shows four prongs on the grapnel, the number in WBC2
  is a guess; the collar behind the head is bronze in the sheet and iron in the battle
  (the sheet rules).
- `make_original.py` makes the enlarged WBC2 pictures again.
- For the next steps: a machine, so no T-pose. The Ballista (T305, T311) took its views
  and high detail from a Blender solid, because Tripo closes open frames; this frame is
  open too. Moving parts: log with head and slings, six wheels.

## Review

Self-review by Claude, part by part against `wbc2-details.md`, with enlarged parts
of each picture; no independent reviewer ran.
