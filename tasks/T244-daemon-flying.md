---
id: T244
title: Daemon option A flying and whipping, as in WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T244-daemon-flying
depends_on: [T241]
area: [art]
scope: [content/art/daemons/aade/**, art/concepts/daemons/daemon/**, tasks/T244-daemon-flying.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the flying poses of VA04 in the Hub and accept them or ask for a change
---

## Goal

Owner request (Hub button, 2026-12-24), a new version of `concept/option-a` from
v003: "A posicao deles in game é voando veja o wbc2 como se posicional voando e
dando chicotadas deve seguir o mesmo principio". Change nothing else.

## What WBC2 does (AADE, AADEf sprites)

- He never stands. Idle and moving: body level, chest down, arms down and
  forward, legs behind, wings spread and a little raised, whip coiled.
- Attack, 16 frames, always in the air: whip arm up and wings beaten down
  (frames 5 to 8), then the arm goes down and forward, wings up, and the whip
  is stretched straight to the ground in front (frames 11 to 13).

## Acceptance checks

- [x] `concept/option-a` v004 (VA04) has `sheet.png` (four flying views) and
      `in-game.png`, based on v003.
- [x] Level flight, wind-up and strike follow the WBC2 frames; no foot on the ground.
- [x] Colours, wings, mask, cloth and whip are those of VA03.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts the poses.

## Implementer report

- No image generator: Codex answered 429 at 13:05 (back at 19:02), Antigravity
  is out until 2026-12-31, Canva has no credits (T226). So the approved sheet
  became a simple solid with bones in Blender and was posed:
  `pose_parts.py`, `pose_daemon.py`, `flying-pictures.py` in
  `art/concepts/daemons/daemon/`.
- It shows pose, wings and size. The skin is stretched at the sides of the body
  and the face is approximate: not the final drawing.
- Next, with Codex after 19:02, if the owner accepts the poses: draw the same
  views with `flying-sheet-prompt.txt` and `flying-battle-prompt.txt`,
  with the VA04 sheet as an extra pose reference.
- For the later steps: the T-pose, rig and clips stay as the pipeline says; the
  pose lives in the clips (hover, fly, whip attack), and wings and whip need
  bones outside the shared skeleton.

## Review

Self-check only: no independent reviewer ran.
