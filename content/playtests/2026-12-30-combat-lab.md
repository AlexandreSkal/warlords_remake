---
title: Combat lab · Movement and battle readability
build: T708 on T706 · L_Field · seed 1
races: [dwarves, humans, orcs]
result: Open — crowding and slow engagement need visual review
decisions: []
---
## What went wrong

The owner reported overlapping fighters in the centre, lost or passive second ranks and front fighters waiting for an opponent to walk up. Spreading the crowd made some fights less active than T701. Judge spacing and time to engage together. A paused rear rank can be correct if there is no path to contact.

## Recorded runs · T708 · 7daf26bc

[Start here · 50 vs 50 at half speed, gameplay beside diagnostics, 6–13 s](/effects-media/t708-ranks-focus.mp4)

| Scenario | Gameplay | Diagnostics | Inspect |
| --- | --- | --- | --- |
| 50 vs 50 · ten wide vs five wide | [Watch](/effects-media/t708-ranks.mp4) | [Analyze](/effects-media/t708-ranks-debug.mp4) | 7–11 s, rear ranks and open shoulders |
| 20 vs 20 · 50 m gap | [Watch](/effects-media/t708-line.mp4) | [Analyze](/effects-media/t708-line-debug.mp4) | 6–10 s, first contact |
| 12 vs giant | [Watch](/effects-media/t708-giant.mp4) | [Analyze](/effects-media/t708-giant-debug.mp4) | 2–6 s, room around the giant |
| 18 vs 14 · six riders | [Watch](/effects-media/t708-flank.mp4) | [Analyze](/effects-media/t708-flank-debug.mp4) | 3–9 s, turn into the rear |
| 30 vs 12 · citadel and two towers | [Watch](/effects-media/t708-siege.mp4) | [Analyze](/effects-media/t708-siege-debug.mp4) | 9–18 s, approach under fire |
| 16 vs 16 · withdraw at 8 s | [Watch](/effects-media/t708-retreat.mp4) | [Analyze](/effects-media/t708-retreat-debug.mp4) | 8–15 s, break contact and pursuit |

Blue and red rings mark team and projected footprint. Yellow lines point to targets. Mint lines show navigation paths and their endpoints. Pink dots flag units outside striking range with a target or path and less than 20 cm net movement over one second. Turning, a blocked path and legitimate waiting can all trigger this. In range does not mean a blow landed.

## Findings and next experiment

- At about 8 s in the 50 vs 50 case, 22 of 95 living units had targets in reach, 18 were moving and 55 were flagged. Twenty remained flagged through every sample from frames 120 to 165. Prioritize this sequence. Compare reachable attack positions on the shoulders and let one fighter reserve each opening. Measure delays and overlaps together against this take.
- In retreat, both sides lost contact by 10 s. The pursuers caught up near 14 s. Check pursuit separately from order compliance.
- The lab build breaks autonomous melee score ties in favor of a reachable enemy. The regression failed before the change and passed after. No paired capture yet isolates its effect on crowds.

Repeat with LAB_OUT set to a fresh directory and run unreal/scripts/combat_lab.sh in the built T708 checkout. The silent films are 1600 × 900 at 15 fps. Raw samples, frame counts and films live in ~/Projects/warlords-media/combat-lab. The Hub serves copies from effects/t708-*.mp4.

## Review queue

| Priority | Issue | What to look for |
| --- | --- | --- |
| P0 | Contact and targeting | First ranks close reachable gaps, hit a reachable opponent on a tie and respect explicit orders. |
| P0 | Footprints and approach | Bodies keep their own space. Two units should not reserve the same opening. Check repeated shuffling and progress around a large body. |
| P0 | Rear ranks | Fill casualties promptly, use reachable sides, avoid long detours when the line is full. |
| P0 | Flank and withdrawal | Riders complete their approach. Units ordered out break contact without turning back or trapping allies. |
| P1 | Weight and animation | Compare small infantry, mounted and giant strides, acceleration, turn radius, foot sliding and weapon reach at game speed. |
| P1 | Impact | Align contact, hit reaction, particles and sound. Check sound separately in a live match. |
| P1 | Readability | Distinguish sides at normal zoom, find the front, separate casualties from living blockers and check silhouettes against buildings. |

## Production recommendation

Continue concepts, buildings and modular parts. Validate one small fighter, one standard foot soldier, one rider and one giant before multiplying rigs and animation sets. Reuse the scenarios after movement, collision or clip changes. Record build, seed and footage. Keep issues open until a side-by-side review confirms the improvement.

## After T713 · ways round, flanks and formations

Dwarves against Orcs without a window (`Battle.Ranks`), share of living units in the first seconds of the fight. Stuck: no blow and no way made.

| Fight | Fighting before | Now | Stuck before | Now |
| --- | --- | --- | --- | --- |
| Equal lines | 62 % | 78 % | 23 % | 7 % |
| Deep block | 36 % | 63 % | 52 % | 9 % |
| Mixed, with Ballistas and Runelords | 61 % | 69 % | 23 % | 13 % |

Runs differ by some points. 200 against 200: a frame of the fight takes 8.1 ms, 7.9 before; the game thread 6.0 ms, 5.1 before.
[Watch · Two Flanks of Dwarves against Orcs](/effects-media/t717-two-flanks.mp4): the rear ranks open, the Ballistas fall back when the Ogres come near (T717).

[Watch · Griffons over a line of Orcs, four times slower](/effects-media/t719-griffons-over-orcs.mp4) and
[the bench fight with 20 Griffons, four times slower](/effects-media/t719-griffons-bench-slow.mp4): they fly straight, over everyone below (T719).

[Humans against Dwarves, two times slower](/effects-media/t721-knights-charge.mp4): the Knights leave the march and charge at their own speed, 571 cm/s, before 283 (T721).

Open: the owner's look at the clash.
