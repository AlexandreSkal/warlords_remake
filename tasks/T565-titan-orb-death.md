---
id: T565
title: The Titan (Dwarf) dies in an orb of lightning that bursts
status: review
implementer: claude
reviewer: claude
branch: claude/T565-titan-orb-death
depends_on: [T559]
area: [art]
scope: [art/models/dwarves/atdx/animation/**, content/art/dwarves/atdx/**, tasks/T559-titan-animation.md, tasks/T565-titan-orb-death.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at animation/death VA03 of the Titan in the Hub and accept it or say what to change.
---

## Goal

Owner, 2026-12-27, in chat, about T559: the death must be an explosion, but VA02 looked very bad; make an orb of
lightning that bursts, because the attack of the Titan will be lightning.

## Acceptance checks

- [x] The clip fits the orb: it lifts the throne, the men go down, all is gone after the burst; `verify.py` passes on the six clips and FBX.
- [x] The film shows the orb growing, drawing in and bursting, from the game camera and from the side.
- [x] In the Hub as `animation/death` v003, for review.
- [ ] Owner accepts it.

## Implementer report

- `Burst` in `make_clips.py` is new; `orb.py` and `orb_film.py` draw the lightning for the film. The other five clips did not change.
- The stretch allowed in Burst is now 18 cm, as in Walk and Run (was 16): the men crouch.
- The lightning is not in Unreal: the Titan is not in the game yet. What to build is in the README of the clips.
- Seen as still frames, not as a moving film.

## Review

Self-review by Claude; no independent reviewer ran.
