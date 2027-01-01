---
id: T727
title: Giant of the Orcs moves with weight, and a cheap page to check movements
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T727-giant-fluid-motion
depends_on: [T674]
area: [art, hub, gameplay]
scope: [art/models/orcs/giant/**, art/pipeline/tools/join_unit.py, art/pipeline/tools/test_join_unit.py, art/models/humans/kit/make_clips.py, art/models/humans/kit/verify.py, art/pipeline/mocap/**, content/art/orcs/giant/**, hub/**, unreal/**, content/effects/**, tasks/T727-*, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 5
attempts: 5
needs_owner_approval: true
waiting_on: owner
owner_action: Look at run, idle, convert and death in the Hub, /production/art/orcs/giant/motion?clip=convert, and say if the arc of the mace is right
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
- [x] Owner approved the two blows, the chain and the new proportions (chat, 2027-01-01); marked in the Hub: rig v004, walk v005, attack v007, attack-back v003, attack-show v001
- [x] Dust of the sweep on the movement page of the Hub; the mace 4 to 9 cm lower where it strikes
- [x] Finer armour (owner: "ajuste fino", keep the identity): rig v005, `light/finish.py`; the joining tool no longer wastes the texture
- [x] Owner approved dust and armour (chat, 2027-01-01): rig v005, walk v006, attack v008, attack-back v004, attack-show v002
- [x] Run, idle, convert and death made again on rig v005, in review; `kit/verify.py` passes. One new free capture (a kneeling fall)
- [x] Owner approved run, idle and death v003 (chat, 2027-01-01). Convert v003 trembled: made again as the arc he drew, v004
- [x] Owner: the arc is good, the hand twists too much. Convert v005: the elbow stays across from the ball and the roll of the hand is smoothed (`calm`)
- [x] Owner approved convert v005 and asked for the game (chat, 2027-01-01)
- [ ] The same waste of texture is in five other units: Iceguard (fills 30%), Rider of the Barbarians (32%), Wyvern (33%), Titan of the Barbarians (37%), Barbarian (38%); others fill 67% or more. Each needs joining, rig and import again, if the owner wants it
- [x] In the game: armour, rig v005 and all clips imported; the two blows take turns without Idle between them (`AttackBack`, `BlowBlend`), contact 29 of 53, `lies` for the new death
- [x] Dust in the game: fan of earth behind the mace (follows the mace as it is drawn), burst where it strikes, dust when knees and face strike the ground. No trail behind the dragged mace
- [x] Films, page `/game/effects`, "Thrown stone": `t727-giant.mp4` (12 dwarves) and `t727-giant-falls.mp4` (three Giants kill one, as even 40 dwarves do not)
- [ ] Owner looks at him in the game
- [ ] The run plays over 543 cm/s only; he goes 465 and no rule makes a Giant charge yet, so a match shows the walk
- [ ] Credits of the two new captures are in `art/pipeline/mocap/README.md`; the game has no credits screen yet

No independent reviewer ran.
