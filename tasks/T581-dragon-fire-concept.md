---
id: T581
title: The fire of the Dragon - concept of a new effect that fits its mouth
status: review
implementer: claude
reviewer: claude
branch: claude/T581-dragon-fire-concept
depends_on: [T531, T536]
area: [art, docs]
scope: [art/concepts/dwarves/aadr/vfx/**, content/art/dwarves/aadr/vfx/concept/**, content/art/dwarves/aadr/art.json, tasks/T581-dragon-fire-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at VFX, Concept (VA01) of the Dragon in the Hub and approve it or leave a note
---

## Goal

The owner refused the fire of T536 (Hub, 2026-12-27, corrected spelling): the fire still looks a bit artificial, give the flames more
life, look at the dragon fire of War for Westeros; and above all the way it leaves the mouth of our dragon: the jet must fit, leaving
correctly, in the right measures of its mouth. Only pictures, `vfx/concept`.

## Acceptance checks

- [x] The old effect and the reference looked at first, frame by frame
- [x] The mouth of the real model measured in the attack clip
- [x] `sheet.png` (six moments at one scale), `in-game.png` and `mouth.png` in the Hub, linked to the approved concept
- [x] The burst is not wider than what it hurts (about 4.3 m; the breath hurts within 3 m around)
- [ ] The owner approves the concept

## Implementer report

Findings, sizes, the effect by moments and what the Unreal stage has to do: `art/concepts/dwarves/aadr/vfx/README.md`.
The main one: in the clip the head looks 41 degrees lower than the jet goes, so no jet could fit it; the clip must change too.
Nothing was changed in Unreal, in the clips or in the rules. No art step was marked.
Small points: in moment 1 and 2 the skeletons stand a little differently; the battle has 8 skeletons, the guide 9.

## Review

Self-review by Claude; no independent reviewer ran.
