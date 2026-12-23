---
id: T137
title: Fix the axe grip and the shield position on Dwarf Infantry
status: todo
implementer: claude
reviewer: claude
branch: claude/T137-dwarf-gear-grip
depends_on: [T132, T136]
area: [art]
scope: [art/models/dwarves/**, art/pipeline/README.md, content/art/dwarves/dwarf-infantry/**, tasks/T137-dwarf-gear-grip.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-gameplay, game-critic]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request in the Hub (`model/assembled` r001, from v002, 2026-12-22):
the axe is not held correctly, its haft comes out of the middle of the
hand; it must sit inside the closed hand as it physically would. The shield
sits too high and must move further along the forearm.

## Context

- `art/models/dwarves/dwarf-infantry/build_assembly.py` creates the sockets:
  - `hand_r_weapon` is a point between the `hand_r` and `middle_01_r` bone
    heads. That is the bone centreline, inside the hand mesh, so the haft
    passes through the palm. The fingers keep Tripo's pose and do not close
    around the haft.
  - `lowerarm_l_shield` is the midpoint of the forearm plus 5 cm outwards.
    With this shield's diameter the rim reaches the upper arm in Idle.
- `verify.py` checks that gear follows its bone, not that the hold is
  plausible, so it passes with both defects.
- Gear must keep an identity transform on its socket (T130 convention):
  move the sockets and pose the fingers, not the gear meshes.
- `Attack` (T132) starts from the Idle pose: rebuild and check it again.
- T134 exports this model to Unreal and also edits `art/pipeline/README.md`;
  its export must be run again after this task.

## Requirements

1. Weapon: the haft lies against the palm, between palm and fingers, and
   fingers and thumb close around it, in every action. Same socket for
   `axe_t1` and `axe_t2`.
2. Shield: strapped to the outside of the forearm, nearer the wrist, with
   the rim clear of the shoulder and the head. No visible gap to the arm.
3. No visible intersection of axe or shield with the body, head or each
   other in Idle, Walk and Attack.
4. New `verify.py` checks, seen failing on the current blend first: haft
   axis outside the palm but within finger reach; fingertips on the far side
   of the haft; shield centre position along the forearm; axe and shield
   against body penetration on sampled frames of every action. Keep the
   existing checks.
5. Close-up renders of the right hand and left forearm (front, side, back),
   the tier stills, Attack per tier and the chain clip.
6. Hub: new versions of `model/assembled`, `model/assembled-t2`, `rig/body`,
   `animation/attack` and `animation/attack-t2` through `art-cli.js`, left in
   review for the owner.

## Acceptance checks

- [ ] New checks fail before and pass after; all older checks pass.
- [ ] Close-ups inspected at full size in Idle, wind-up, hit and recovery.
- [ ] Owner approved the new versions in the Hub.

## Implementer report

## Review
