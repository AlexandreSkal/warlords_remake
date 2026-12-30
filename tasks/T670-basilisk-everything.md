---
id: T670
title: "Basilisk: do everything, up to the Unreal game"
status: in-progress
implementer: claude
reviewer: claude (subagent art-reviewer, for the art)
branch: claude/T670-basilisk-everything
depends_on: []
area: [art, gameplay]
scope: [content/art/minotaurs/basilisk/**, art/models/minotaurs/basilisk/**, unreal/units/basilisk.json, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, content/effects/**, content/mechanics/attack-rate.json, content/mechanics/missile-flight.json, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: "Look at the Basilisk in the Hub and in a match, and hear its voice"
---

## Goal

The owner pressed "Do everything" for `minotaurs/basilisk` in the Hub: rig, animation, Unreal, voice, picture and VFX, without waiting for the owner
between the stages. The subagent `art-reviewer` takes the owner's place for the art of this unit (T650).

## Done

- **Models mended.** The reviewer refused `model/body` and `model/light` v001 (holes through the snout, melted teeth) and v002 (teeth stuck on the lips).
  v003: `light/mouth.py` cuts all between the lips out, builds a dark hollow and stands the teeth in it; pupils are slits.
- **Rig and clips made**, not published yet: see `art/models/minotaurs/basilisk/README.md`.

## Next

1. Verdict on the models v003, then publish and review the rig and the clips.
2. Voice and card picture. 3. Unreal import, audit, pictures of a match. 4. VFX: concept, code with tests, films.
5. Summary, `art-cli.js auto minotaurs basilisk end`.

## Review

(In the Hub, by version.)
