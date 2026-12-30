---
id: T670
title: "Basilisk: do everything, up to the Unreal game"
status: blocked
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
owner_action: "Say if one tooth of the light model may be mended (v004) or v003 is good, then start the rest again; hear the voice"
---

## Goal

The owner pressed "Do everything" for `minotaurs/basilisk` in the Hub: rig, animation, Unreal, voice, picture and VFX, without waiting for the owner
between the stages. The subagent `art-reviewer` takes the owner's place for the art of this unit (T650).

## Done

- **High detail model** `model/body@v003`: passed. `light/mouth.py` cuts all between the lips out, builds a dark hollow and stands the teeth in it.
- **Voice** `voice/lines@v001`: passed, not yet read into Unreal (`import_voices.py`). The text "Yee-haw!" of `AOXXReady` is very probably a roar misheard.
- **Card** `picture/card@v001`: passed at the third drawing (`card-fix.txt`), in the game from the next match on.
- **Effect concept** `vfx/concept@v001`: passed. Six remarks of the reviewer to carry into the effect are in the Hub (heap no wider than the
  victim, the streak starts at the eye and keeps a bright core up to the hit).

## Stopped here

**`model/light` was refused three times: v001, and the two new versions v002 and v003. The rule of a "Do everything" run stops at two, so there
is no v004 without the owner.** What is left of v003 is small: one lower tooth on the left (x near .46 in the frame of `mouth.py`) is almost
buried in the shelf and shows as a splinter. Remarks: the root of the upper left tooth near x .45 shows under the lip; a notch in the right
lower lip near x .46; a bright line on the right jaw.

Everything below hangs on it, so nothing of it is approved:

- **Rig and clips** v001 are in the Hub. The reviewer passes all of them if the light model passes, but `animation/death`: the body lies like a
  bridge (head 5.6 cm, root of the tail 17 cm over the ground) and the forelegs cut into the neck. `animation/verify.py` needs a check for both.
  The films of Idle, IdleLook, Attack and Death have few frames a second; publish them at 24 (`film.py ... every=1`).
- **Unreal** not begun in the game. The unit file, its row in `art` of `unit-standard.json` and `["basilisk", 23, 46]` in `contact` of
  `attack-rate.json` are in commit `e7963c22`, taken out again until the model is approved. The FBX brings no ORM picture.
- **Effect** not made. Plan: a colour of its own in `magic` of `content/effects/settings.json`; red glow at the eyes from the wind-up on, pale
  ribbon with dust along the shot, chips by `UWarStones`, and a victim that turns grey (a colour out of range in `SetCloth`, read by
  `light_unit_color.ush`) and breaks into stones. The Titan of the Orcs has the same bolt in WBC2 (EMM5).

## Next

1. The owner says whether the tooth may be mended (v004), or takes v003 as it is.
2. Rig and clips again from it, with the Death mended; Unreal, audit, pictures of a match; the effect.

## Review

By `art-reviewer`, by version in the Hub.
