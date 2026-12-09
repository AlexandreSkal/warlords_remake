---
title: Maps, world and campaign
area: World
order: 1
status: draft
---

## Summary

Warlords needs two layers. One is a strategic campaign map of regions to conquer, where the hero and retinue persist. The other is the tactical battle maps where RTS play happens. The campaign map gives choice and long-term goals. The battle maps have to feel varied even though they are built from reusable pieces. The main tensions are mission variety against production cost, and freedom of choice against a difficulty curve you can control.

## Good practices

- **Make each mission a small game of its own.** Give it a twist on objectives, terrain, timers or enemy behaviour, so it doesn't feel like a skirmish. Build missions from a library of base templates (hold, escort, assault, raid, race) and vary them.
- **Prototype missions in-engine early and plan to rework or cut many.** Paper designs rarely survive the first playtest.
- **Give the region map visible stakes.** Each region shows its reward (resources, a new race or unit, an item, a hero recruit), its difficulty, and what it unlocks. Branching should be legible, with no hidden bad paths.
- **Fix the start and end, branch the middle.** This bounds content and keeps the difficulty curve tunable.
- **Use time-limited or competing offers** (two distress calls, pick one) to create meaningful choices without an exponential number of branches.
- **Make between-mission upgrades a budget, not a checklist.** The player should only be able to afford about two-thirds to three-quarters of the options in one campaign, which supports replay.
- **Give skirmish maps defined regions with special resources and slot limits.** Make expansion cost rise with each region, which deters early rushes and paces growth.
- **Use few, well-learned maps for competitive play.** Use procedural or semi-procedural maps for skirmish and campaign filler only if the generator is tested against a quality bar.

## Lessons from reference games

- **Warlords Battlecry II:** a sandbox campaign of 67 regions with no elaborate story. The start depends on the chosen race, and conquests unlock more races. This is strong for replay but weak on narrative and on authored variety.
- **StarCraft II (Browder):** every mission is built around a unique mechanic, such as rising lava or a night/day swarm cycle. Prototypes are playable in about two weeks, but polishing takes three to four months. Choices are rare, clearly flagged, and mostly affect secondary characters.
- **Dawn of War II:** a non-linear campaign across several planets, with no base building and a squad picked before each mission. Critics said maps were reused too often and missions felt repetitive by the end.
- **Company of Heroes 3:** Relic said its ambitious dynamic campaign map never came together and that they "bit off more than they could chew". This is a warning about the scope of a strategic layer.
- **Age of Empires II DE:** the campaign team revised legacy missions so that each scenario feels distinct. Reviewers noticed when one campaign reused another's mission structures.
- **Northgard:** a tile-based territory map where colonizing costs more each time and tiles have building-slot caps. Victory conditions that appear mid-game force players to adapt.

## Common risks

- A sandbox region map where battles become interchangeable skirmishes, so the player grinds rather than plays.
- Too many branches and too many hand-authored maps for the team's size.
- Snowballing across regions: the strong player gets stronger, the weak player gets stuck.
- Tying a strategic-layer feature such as a dynamic campaign to an engine before battles are fun.
- Reusing maps without changing objectives, which critics notice immediately.

## Open questions for Warlords

1. Is the campaign a sandbox region map (WBC-style), a branching authored story, or a hybrid with fixed story regions inside a sandbox?
2. How many hand-authored battle maps versus templates or procedural maps can the team realistically build?
3. Can the enemy counter-attack on the campaign map, or is the map static?
4. What does conquering a region grant: resources, a race unlock, a hero recruit, items or retinue slots?
5. Do you fight on the campaign map in real time or turn-based, or is it only a menu?
6. Are skirmish and multiplayer maps symmetric and hand-made, generated, or both?
7. How does campaign difficulty scale with the hero's level and the number of regions held?

## Sources

- [Lead designer Dustin Browder on story and map design in StarCraft II – Game Informer](https://gameinformer.com/games/starcraft_ii_wings_of_liberty/b/pc/archive/2009/10/30/feature-lead-designer-dustin-browder-on-story-and-map-design-in-starcraft-ii)
- [Warlords Battlecry 2 retrospective – Gamepressure](https://www.gamepressure.com/newsroom/strategy-with-unique-dynamics-in-which-character-development-was/z97990)
- [Warhammer 40,000: Dawn of War II – Wikipedia](https://en.wikipedia.org/wiki/Warhammer_40,000:_Dawn_of_War_II)
- [Relic on Company of Heroes 3's dynamic campaign – PC Gamer](https://www.pcgamer.com/games/strategy/relic-thought-company-of-heroes-3s-ambitious-dynamic-campaign-would-eventually-come-together-but-it-didnt-we-bit-off-more-than-we-could-chew/)
- [Meet the Team: Cedric Van de Sande, Campaign Lead – Age of Empires](https://www.ageofempires.com/news/meet-team-cedric-van-de-sande-campaign-lead/)
- [Crafting the multiple victory states of the RTS Northgard – Game Developer](https://gamedeveloper.com/design/crafting-the-multiple-victory-states-of-the-rts-i-northgard-i-)
