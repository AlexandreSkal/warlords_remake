---
id: T634
title: High detail and light models of the Barbarian
status: done
implementer: claude
reviewer: owner
branch: claude/T634-barbarian-high-model
depends_on: [T621, T622]
area: [art]
scope: [content/art/barbarians/barbarian/**, art/models/barbarians/**, tasks/T634-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: Look at the 3D models of the Barbarian, body, shield and spear
---

## Goal

Owner, 2026-12-29 (chat): find every art flow that waits for Tripo and start it.

## Context

What the backlog showed on 2026-12-29, 21:20:

- Barbarian: the only unit outside the Humans at the step `tripo`, with body, shield, spear and all views approved. Done here.
- Mercenary, Knight, Knight Lord, Pegasus, Titan and Hero of the Humans: at the step `tripo` too, run by the session of T607.
- Reaver: T-pose and views wait for the owner, his weapon is not drawn alone yet (T630). Not run.
- Thrall, Rider, War Dog, Titan of the Barbarians: no T-pose yet. Not run.
- Axe Woman (T616) and Rune Elder (T617): past Tripo, open worktrees with work of other sessions.

## Implementer report

- In the Hub, `/production/art`, Barbarian: `model/body`, `model/shield`, `model/spear` and `model/light` v001, all waiting for the
  owner; nothing approved or marked by the agent.
- Body and shield: one Tripo HD v3.5 run each, like the views. Bone of the shield put back to ivory by `ivory.py`.
- Spear: the Tripo run was not usable (roots along the shaft, blade too thick). Made in Blender from the approved views.
- Light: 5,920 triangles together of 6,000; `verify.py` passes. How: `art/models/barbarians/barbarian/light/README.md`.
- Tripo: three runs, about 135 credits by the reference table; the balance cannot be read from here.
- Editable light `.blend` files: `~/Projects/warlords-media/barbarians/barbarian/light/`.
- Known: the brackets of the shield grip are a little angular in the light model, seen only from behind and close.
- Not rigged, not seen in Unreal. No independent reviewer ran.
- Next: approval, then join and rig (`blender`).

## Review

The owner approved the four models on 2026-12-29 (chat).
