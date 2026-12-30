---
id: T681
title: Thrall of the Barbarians, voice, card and approval in the Unreal game ("Do everything")
status: review
waiting_on: owner
owner_action: "Look at the Thrall in the game (VA04), hear his voice, and mark 'Check in the game'"
implementer: claude
reviewer: art-reviewer
branch: claude/T681-thrall-do-everything
depends_on: [T658]
area: [art]
scope: [content/art/barbarians/thrall/**, content/ui/pictures/**, art/concepts/ui/card-style/**, content/voice/wbc2-lines.json, content/art/unreal-units.json, unreal/scripts/**, unreal/units/thrall.json, unreal/NOTES.md, tasks/T681-*, PROGRESS.md]
validation: [manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `barbarians/thrall`, the builder of the Barbarians, Minotaurs and Orcs: what is left
is Unreal, voice, picture and effects, each result approved by a new `art-reviewer`.

## State

Imported by T658; imported again here, because his chest had a hole (below).

- [x] Unreal: `model/assembled` v004 (reviewer: pass), after v002 and v003 were refused; in the primary checkout too, with the audit
- [x] voice: `voice/lines` v001 (reviewer: pass; no person heard it)
- [x] picture: `picture/card` v001, class worker, in the game (reviewer: pass)
- [x] VFX: none. He strikes with bare hands; `reverse-engineering/notes/effects.md` names nothing for him
- [x] voices imported into Unreal of the primary checkout (`import_voices.py`)
- [x] `art-cli.js auto barbarians thrall end`

## Reviews of the unit in the game

| Version | Refused for |
|---|---|
| v002 (T658) | the blow of the film hits nobody; he neither runs nor dies |
| v003 | first film that shows his front in the game: a black hole at the breastbone (wind-up, death), a ledge under the chest; the dead leg sinks into sloping ground. (A first review of v003 failed only because two of its files had not been added) |
| v004 | passed |

Cause of the hole: Unreal finds no valid bind pose in the FBX with clips and takes the first frame of Idle for it. The Thrall is stooped there, so
the fold of his belly became his resting shape and tore open in every clip. With `"rest": true` in `unreal/units/thrall.json` the mesh comes from a
second file in the T-pose (`SK_Thrall_Rest.fbx`): he rests at 185 cm, before at 160. Model and clips did not change. The other light units still
import the old way; set `rest` for one that shows such a tear ("Light units" in `unreal/NOTES.md`).

## Tests in the primary checkout, after the merge and the new import

`Warlords.Game` without the three building upgrades of the screen: 260 pass, 1 fails, `Wolfrider.Blow`. It failed at 15:11 too, before this
import (15:19), and belongs to T677, merged since then. `Hud.Screen.EyrieUpgrade` and `PalaceUpgrade` (12 GB) and `Hud.Screen.Upgrade` (22 GB) did not
run: no free memory. Nothing of this task touches them. Hub: 414 of 414.

## Left for the owner

- Remarks of the reviewer, not blocking: a dark spot at the left of the back when he stands (shadow in a deep fold, the mesh is closed there); hair
  and headband look like a brown beret from far (v003); a few white pixels at the edge of the back flap.
- Nobody heard the voice. The weight of the blow and the stooped stance at rest are a matter of taste.
- "Check in the game" (`audit`) is the owner's to mark.
