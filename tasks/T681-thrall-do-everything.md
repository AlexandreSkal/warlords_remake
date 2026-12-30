---
id: T681
title: Thrall of the Barbarians, voice, card and approval in the Unreal game ("Do everything")
status: in-progress
implementer: claude
reviewer: art-reviewer
branch: claude/T681-thrall-do-everything
depends_on: [T658]
area: [art]
scope: [content/art/barbarians/thrall/**, content/ui/pictures/**, art/concepts/ui/card-style/**, tasks/T681-*, PROGRESS.md]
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

Imported, audited and tested by T658 already: not imported again.

- [ ] Unreal: `model/assembled` v002 and v003 refused, see below
- [x] voice: `voice/lines` v001 (reviewer: pass; no person heard it)
- [x] picture: `picture/card` v001, class worker, in the game (reviewer: pass)
- [x] VFX: none. He strikes with bare hands; `reverse-engineering/notes/effects.md` names nothing for him
- [x] voices imported into Unreal of the primary checkout (`import_voices.py`)
- [ ] `art-cli.js auto barbarians thrall end`

## Reviews of the unit in the game

| Version | Refused for |
|---|---|
| v002 (T658) | the blow of the film hits nobody; he neither runs nor dies |
| v003 | first film that shows his front in the game: a black hole at the breastbone (wind-up, death), a ledge under the chest; the dead leg sinks into sloping ground. (A first review of v003 failed only because two of its files had not been added) |

What is known about the hole: the light model, the FBX for Unreal and its clips are whole in Blender with one sided faces, and the normal and
ORM pictures are clean there. Suspect: the version for a distance that Unreal makes (45% of the triangles).
