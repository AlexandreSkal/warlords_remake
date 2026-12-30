---
id: T687
title: Prison of the Orcs, from the approved sides to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T687-prison-do-everything
depends_on: [T633, T665, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/prison/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/**, unreal/**, content/ui/pictures/**, tasks/T687-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Prison, all that is left: construction stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/prison`.

## Decisions

- One solid written by script, `art/models/orcs/buildings/prison.py`, with the kit of T667: finished building, stages, work and light model come
  from one place. No Tripo, no credits. The sides approved by the owner (`views/body` v001) stay; the solid follows them and the sheet.
- 14 x 13 x 14.5 m in the model, half of it in the match (`art/pipeline/styles/orcs.md`). The door is 3.4 m high: an orc of 3.7 m stoops, as they do.
- Stages at .2135 and .3315 of the work (`moments` of the design): nothing is on its way then. The cages are put together from the beam down;
  the two behind when the scaffold is gone.

## Reuse list (no Tripo model is made)

| Part | Proposal | From |
|---|---|---|
| Logs with tips and rope, beams, door posts and bars | reuse | `kit.py` `log`, `rope` |
| Horn wreath, spikes on the ground | reuse | `kit.py` `horn` |
| Boulders, clay lumps round the door | reuse | `kit.py` `stone` |
| Round brick wall with door and window, swollen clay collar, stair | new by script | the kit has only straight walls; materials `mudwall` (drawn with Codex from the approved back view), `mud` |
| Four cages, chains, barred window | new by script | `parts cage chain bars` finds none; material `oldiron`; the chain of the Minotaur's flail (`model/flail` v001) has over ten times the triangles a link may have here |
| Blue band inside | new by script | material `blue` |
| Scaffold, crane, stock, work, export, film | reuse | `site_orcs.py`, `art/models/humans/buildings/` |
| What a destroyed Prison leaves | new by script | `ruin()` of the design with `kit/run.py ruin` (T685): `make_rubble.py` turned the cages into splinters |

## Reviews

| Asked | Verdicts |
|---|---|
| Reuse list | pass |
| Stages | v001 fail (brick too regular, pieces half laid), v002 fail (a course of brick in the air), v003 pass |
| Models | v001 fail (seen through at the door, horn roots, spikes in the rocks), v002 pass, v003 pass |
| Film | v001 fail (cages through the spikes, load inside the logs), v002 fail (cages fly, dark slab falls in), v003 pass |
| Card | pass |
| In the game | v001 fail (one flat grey frame as the building is finished), v002 pass |

Effects: none. The Prison has no attack, spell or missile of its own (`reverse-engineering/notes/effects.md`); dust, fire and fall are those of every
building. `vfx/attack` stays empty.

## In the game

- `/Game/Warlords/Prison/BP_Prison`, three versions by distance (14,659 / 7,330 / 2,638 triangles), the work by `Progress`, its own ruin. Built in a
  real match by its button and by B, R, also turned (R while it is placed).
- The blue band lies in the shade of the logs and red was lost there: `b.dye` of the design makes the colour of the side stronger, only in Unreal.
- **For every building**: a model of the match asked for its shaders when it was first seen, so the frame in which a building was finished was drawn in
  the flat grey of the engine. `AskForShaders` in `WarBuildingLook.cpp` asks as the model is loaded. Measured frame by frame: grey in all of five
  matches before (also with the precaching of PSOs off), in neither of two after. No unit test: the tests draw nothing.
- Tests of 2026-12-30: `Warlords.Game.Buildings+Warlords.Game.Orcs` 62 of 62; after the merge, in the primary, these with Base, Humans, Economy and Combat: 125 of 125; Hub 414 of 414.

## Done and next

Done: stages, high and light model, construction film, card, the game. No effect to make. Next, for the owner: look at it in the game and mark the step
`game`; judge whether the colour of the side, seen only inside the ring of logs, is enough in a full base. Small remarks of the reviewers left as
they are: cages darker than the concept, clay faceted from close by, tall crane, the last eighth of the film is still, flat facets on a cage of the ruin.
