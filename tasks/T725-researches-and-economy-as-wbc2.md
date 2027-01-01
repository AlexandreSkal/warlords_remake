---
id: T725
title: Researches, economy and limits as in WBC2
status: review
implementer: claude
reviewer: codex
branch: claude/T725-researches-and-economy-as-wbc2
depends_on: [T607, T666]
area: [gameplay, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Economy/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Weather/**, content/mechanics/**, content/balance/**, content/mechanics-map/**]
validation: [unit]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: play a match with the army limit of 1.5 times WBC2 and say whether it stays
---

## Goal

Every research on sale does in our game what it does in WBC2, for living and new units, and the numbers of economy and limits are those of
WBC2 (owner, 2027-01-01: "quero que as mecanicas funcionem exatamente como no wbc2 agora"). The army limit is 1.5 times WBC2 for the time being
(owner, 2027-01-01: "por enquanto aumenta em 50% ao inves de dobrar, vamos testando").

## Context

Found in the program: income 0x431700; melee and hero rules 0x51ca20, 0x51cd20, 0x512a20; Brew 0x4c8b60, 0x51e2e0; Paladin 0x429180; Flaming
Arrows 0x51ce42, 0x429aa0; burning 0x51dce0, 0x5139f1; Holy Relic 0x51a250; Cathedral 0x4ca250; army 0x528f80. All prices, times and needs of the
researches of the three races were compared with Help.cfg and Building.cfg by script: four prices were wrong, no time and no need.

## Scope

As above, and `RTSSelectionRings.cpp` for the memory lost without a screen.

## Requirements

1. Income I to III pay. 2. Dwarven Brew works, with key and button. 3. Weaponsmith and Mithril for who strikes by hand on the ground; heroes only
gain armor, view and morale. 4. The researches of the Humans, but Spell and Arcane Research. 5. Prices. 6. Army limit. 7. Army points, build times,
views, sight of the computer. 8. A test that walks every research on sale.

## Acceptance checks

- [x] `Research.All` walks every research without `waits` of the three races and asks for a change, in who lives and who comes.
- [x] Each action by command, key and button (`Research.Brew`, `Humans.Powers`).

## Implementer report

Each test was seen to fail first for its reason; then all pass: Combat, Buildings, Humans, Orcs, Computer, Economy, Research, Weather, Vision,
Record, Start, Hero, Effects, Base, Battle, Sound, Voice, Music, Campaign and every Hud test (one group at a time, peaks about 5 GB).

- Three matches of two computers (L_Match, seeds 1 to 3): all ended, 19:53, 23:05 and 28:12. Money and not the limit holds the armies (at most
  64 of 90), so the plan of the computer stays; it only learns Dwarven Brew too.
- Memory: a test with something selected lost 3 MB in each frame without a screen, because the engine drops an upload to a texture without a
  resource and does not free it (`RTSSelectionRings.cpp`). Humans.Powers grew to 27 GB. The game with a screen was never affected.
- WBC2 says otherwise than the audit: a Spider is half a point, not 2 (two share one point, pooled with bats).
- Not done: Spell and Arcane Research keep `waits` (spells of the hero); a berserk unit keeps 1 hit, in WBC2 it dies; Fire Elementals,
  Salamanders and heroes do not set alight; the panel of a unit does not say that it is drunk or burns (T726 has the panel); the plan of a
  computer for the Humans stays on the branch of T647.

## Review

