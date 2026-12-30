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

- [ ] Unreal: `model/assembled` v002 refused (in its film the blow hits nobody and he never runs); v003 is a new film, no new import
- [x] voice: `voice/lines` v001 (reviewer: pass; no person heard it)
- [x] picture: `picture/card` v001, class worker, in the game (reviewer: pass)
- [x] VFX: none. He strikes with bare hands; `reverse-engineering/notes/effects.md` names nothing for him
- [ ] voices imported into Unreal of the primary checkout (`import_voices.py`)
- [ ] `art-cli.js auto barbarians thrall end`
