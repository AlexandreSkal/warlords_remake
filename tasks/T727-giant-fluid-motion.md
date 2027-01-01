---
id: T727
title: Giant of the Orcs moves with weight, and a cheap page to check movements
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T727-giant-fluid-motion
depends_on: [T674]
area: [art, hub, gameplay]
scope: [art/models/orcs/giant/**, art/models/humans/kit/make_clips.py, art/models/humans/kit/verify.py, art/pipeline/mocap/**, content/art/orcs/giant/**, hub/**, unreal/**, content/effects/**, tasks/T727-*, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 5
attempts: 5
needs_owner_approval: true
waiting_on: owner
owner_action: Look at attack-show (four blows in a row) in the Hub, /production/art/orcs/giant/motion?clip=attack-show, and say what to change
---

## Goal

The Giant looked stiff. His movements are made again, realistic and heavy, without following WBC2, and the owner has a cheap way to check each change.

## Decisions of the owner (chat, 2027-01-01)

1. Heavy: long strides, trunk and shoulders sway. The stride is his normal way to move; a run only when he charges. Speed on the map stays.
2. Free captured motion; a better rig, with more movement in the body, if it is needed. No Tripo credits.
3. Strikes with both hands and turns his body, so that the arms do less (fourth round; one hand was tried and not liked). Two blows, one each way. The end of one leads into the next without a stop. His proportions may change a little for it. Walking, he drags the mace behind him because of his size.
4. Time of a blow and damage stay (1.1 s, 50).
5. Splash stays as it is for now (1.5 cells round the target); other shapes are tried later.
6. Dust: the sweep scrapes the ground and raises a fan of earth and dust behind the mace, and a burst where it strikes. It must not hide the fight.
7. Death: staggers, lets go of the mace, falls on his knees and then on his face. The mace falls apart from him, the body raises dust.
8. To check: a page in the Hub with before and after; Unreal and a short film against 12 enemies only after approval.
9. First Attack and Walk, then run, death, idle and converting.

## Progress

- [x] Rig v003: shoulder plates stiffer. Attack v003 and Walk v003, in review. `kit/verify.py` passes, with limits of his own in `keys.py`
- [x] Page `/production/art/<race>/<unit>/motion`
- [x] Second round after the owner's answer: Attack v004 (one hand) and Walk v004 (drags the mace). The mace is clear of the body, `cross` is out of `LIMITS`
- [x] Owner approved Walk v004 (2027-01-01)
- [x] Third round: Attack v005 without the flicker of the arm, and a second blow the other way, AttackBack v001 (owner asked for two, one or two hands as it is simpler)
- [x] Fourth round: Attack v006 and AttackBack v002 with both hands; rig v004 with longer arms and a smaller belly; Walk v005 on it
- [x] Fifth round: the two blows are one chain, the end of each begins the other (Attack v007, AttackBack v003, AttackShow v001); knees, feet, shoulder plates and wrists mended frame by frame, head moves more. No new bones were needed
- [ ] Owner approves Attack, AttackBack and the new proportions (then run, idle, convert and death are published on rig v004 too)
- [ ] The game takes turns with the two blows without going back to Idle between them, and fades from and to Idle: import, renderer, contact table and tests know one Attack so far
- [ ] Dust of the sweep, perhaps a trail behind the dragged mace, import into Unreal, film
- [ ] Run faster than the stride and used in a charge, death, idle (mace resting where the Walk begins), convert
- [ ] Credits of the two new captures are in `art/pipeline/mocap/README.md`; the game has no credits screen yet

No independent reviewer ran.
