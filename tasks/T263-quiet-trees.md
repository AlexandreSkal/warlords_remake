---
id: T263
title: A second kind of tree, quiet and dark, after War for Westeros
status: retired
implementer: claude
reviewer: claude
branch: claude/T263-quiet-trees
depends_on: [T235]
area: [art, performance]
scope: [unreal/**, tasks/T263-quiet-trees.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: The new map layout; trees are chosen after it
---

## Goal

Owner (2026-12-24), after testing T235: the trees still look bad, the ground
is good. Research a second option: less alive, less colourful, trees that do
not call attention because they are not the focus. Follow War for Westeros.

## Research (2026-12-24)

Lit part of the crowns, measured on Steam screenshots and our captures:

| | rgb | saturation | against its grass |
|---|---|---|---|
| Westeros, north | 16 23 29 | 0.39 | much darker (grass 63 74 68) |
| ours, leaf trees | 49 60 18 | 0.71 | |
| ours, spruce | 43 43 24 | 0.43 | |
| ours, desert pine | 107 108 69 | 0.40 | brighter (grass 100 95 74) |

One screenshot each, in different light: a direction, not exact targets.
Theirs: mostly narrow conifers, dark and bluish, at the edge of the field in
small groups with rocks between them; few round trees.

Ways to build them:

1. Ordinary meshes with a few levels of detail and a picture for the far one,
   no Nanite voxels. Avoids the engine code that made our leaves blink (T235).
   Not tested yet: masked leaves can shimmer too.
2. Free start: the Poly Haven fir (CC0) already in `SourceArt/PolyHaven`.
3. Paid, Fab, prices read today: Nordic Conifer Biome (BRL 423, 4.6 of 5 from
   66 ratings, billboards, snow), Norway Spruce Tree Pack (BRL 282, 4.8 from
   5, 20 trees, billboards), DZ Trees (BRL 282, 60 trees, no rating, no far
   picture mentioned), Xfrog EU Conifers (BRL 282, no rating). None states
   support for 5.9. All are marked "Allows usage with AI: No": read the terms first.

## Acceptance checks

- [x] A test wood of the new trees beside the present one, same camera.
- [ ] Crowns darker than the grass and near the reference in saturation.
- [ ] Blinking at rest and moving (`film_rest.py`, `film_pan.py`) below today's.
- [ ] Frame time in the woods not worse than 19.5 ms at 4K.
- [ ] Owner chooses before the whole map changes.

## Result (2026-12-24)

The owner said yes to the test wood and to merging T235. Made from the free
Poly Haven fir twigs, in the test map `L_QuietTrees`; numbers in
`unreal/NOTES.md`, "Quiet trees (T263)"; picture `unreal/captures/t263-today-and-quiet.jpg`.
Open: the owner's choice, the timing of the big closed forest, dry trees for
the desert. Crown colour was judged by eye against the reference, not measured.
Not reviewed by an independent critic.

## Decision (2026-12-24)

Refused by the owner after playing it: "não ficou bom". The owner is studying
another map layout, for coherence and speed; trees wait for it. The owner also
missed the match screen: the test map keeps the old camera game mode, so the
next look test must run with `WarGameMode` and its screen.
Scripts and the test map stay on this branch, not merged.
