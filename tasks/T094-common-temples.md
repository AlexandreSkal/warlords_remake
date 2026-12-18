---
id: T094
title: Common temples as convertible map buildings
status: done
implementer: claude
reviewer: codex
branch: claude/T094-common-temples
depends_on: [T093]
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-17: the Common race in the Hub (T092) has the temples that
make dragons, angels, demons and elementals. Put them on the map as neutral
buildings that work like mines: whoever converts a temple trains its
creatures; if the enemy converts it, it becomes theirs; if it is destroyed it
comes back after some time.

## Context

WBC2 data (`reverse-engineering/extracted/xcr/System/Building.cfg`,
`[PRODUCTION]`, side H; units in `units-merged.json`):

| Temple | Code | Trains |
|---|---|---|
| Celestial Temple | BTCE | Archon (AAAR) |
| Dragon Temple | BTDR | Dragon (AADR) |
| Elemental Temple | BTEL | Air, Fire, Earth, Water Elemental (AAEA, AAEF, AAEE, AAEW) |
| Infernal Temple | BTIN | Daemon (AADE) |

Temples have 600 hits, armor 4 and no race. Unit prices: Archon 600 gold +
600 crystal, Dragon 1000 gold + 1000 crystal, Daemon 550 gold + 550 metal, Air
300 crystal, Earth 300 stone, Fire 100 metal + 250 crystal, Water 200 crystal.
Take hits, armor, damage, speed and flight from `units-merged.json`.
Mine conversion, attack and the 240 s rebuild are in `simulation/world.hpp`
(`Deposit`, `convert()`, `rebuild_ticks`). Reuse them; do not copy them.

## Requirements

1. The four temples start neutral on the sites T093 left free. One of each.
2. Hero and Palace convert a temple within reach, the same way and speed as a
   mine. Converting takes it from the enemy too, cancelling its queue.
3. The owner trains the temple's units from it (button and key, like other
   recruits), paying the WBC2 prices. Any race may use a temple.
4. Temples can be attacked. Destroyed, they stay a ruin and come back neutral
   after the mine rebuild time.
5. Fog: show the last seen owner, as for mines.
6. Red converts and uses temples within what it has explored.

## Acceptance checks

- Simulation tests that fail first: convert, train, enemy reconversion,
  destruction and return, red use.
- Every temple unit by button and by key in `game/economy_test.gd`.
- `game/verify.sh` passes; check on screen. Mark guesses (models, ranges).

## Implementer report

Claude, 2026-12-17 (manual session, no independent reviewer ran).

- Temples are buildings with team 0, not mines: `human_buildings` gains
  `celestial/dragon/elemental/infernal temple` (600 hits, armor 4; combat 10
  and radius 190 are guesses) and `temple(kind)`. That reuses the building
  conversion (`buildings_in_reach`, `take_over`, which clears the queue), the
  recruit queue, rally, fog memory and attacks; only the return after
  destruction borrows `Deposit::rebuild_ticks` (240 s).
- Scene: `temple_sites` entries name a kind; the fixture places one neutral
  temple per site through `World::add_temple`. Temples take ids from
  900000000 up, so map ids do not shift the ids of what players make. Four
  kinds cannot be mirrored: Celestial and Dragon stand on blue's half,
  Elemental and Infernal on red's (all 36 units from the centre line).
- Six new roles (Archon, Daemon, four Elementals) with stats from
  `units-merged.json` (AAAR, AADE, AAEA/F/E/W); speed mapping and sight are
  guesses; elementals cause fear (Terror from T088). Not modelled: Earth
  Elemental's x4 damage to buildings, Fire Elemental setting units alight.
  Temple creatures do not garrison towers. Dragon is trained by the Eyrie
  (Lv 3) or the Dragon Temple; `recruit_type(role, site)` picks the row.
- Recruit prices and times from Building.cfg / units-merged (Archon 600g
  600c 120 s, Dragon 1000g 1000c 360 s, Daemon 550g 550m 90 s, Air 300c
  80 s, Fire 100m 250c 80 s, Earth 300s 80 s, Water 200c 60 s). Any race may
  use a temple (`usable`).
- Destroyed: the temple leaves `World::ruins()` and comes back neutral, full
  hit points, at the same place after 240 s. Godot draws explored ruins as
  broken columns with the seconds left.
- Neutral temples are never attacked automatically; a player order can.
- Red: its Hero counts explored temples it does not hold (by its memory) as
  conversion targets, sorted with mines by distance from camp, walks there
  and converts; `reinforce` then trains temple creatures like other units.
- Godot: temple model (placeholder shrine, glow in the creature colour,
  owner banner; grey for neutral), placeholder creature shapes
  (`game/visuals/common.gd`), grey name badge for neutral temples. Keys 1–4
  and buttons train from a selected temple.
- Tests: `simulation/temple_test.cpp` (records, Hero and Palace conversion,
  training at any race, enemy reconversion with queue loss, ruin and return,
  neutral left alone, red converts and trains), fixture checks the four
  temples, `exercise_temples` in `game/economy_test.gd` (V converts four;
  every creature by key and by button). `make -C simulation test` and
  `game/verify.sh` pass.
- Not checked on screen: Godot screenshots come out blank in this session.

## Review
