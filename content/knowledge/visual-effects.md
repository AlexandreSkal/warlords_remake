---
title: Special effects and blood
area: Player experience
order: 3
status: draft
---

## Summary

An effect in an RTS is information first: who was hit, from where, how wide, who is out of the fight. Of our three references, Age of Empires IV avoids blood on purpose, StarCraft II uses a lot in short bursts, and War for Westeros leaves a dark, bloody field. Warlords follows War for Westeros in look and StarCraft II in discipline. Films of what we have are in the Hub under **Effects**; the data is `content/effects/library.json`.

## Good practices

- **As wide as what it does.** A burst has the radius of its damage. StarCraft II's Psi Storm is drawn exactly, so the player sees whether it hits.
- **Quick in the air, slow on the ground.** The flash lasts under a second; stain and burnt mark stay and tell where the battle was.
- **One look for each cause.** Blood for blades, black marks and flames for fire, dust for stone. No fire flash on a stone.
- **The dead must not look alive.** StarCraft II takes the team colour off a body.
- **Blood is a setting**, not a fact: countries and players differ. StarCraft II had to change its blood for Korea and Germany; Total War sells it apart.
- **Only for show.** No effect changes the match. In Age of Empires IV the falling pieces are cosmetic too.
- **Fixed limits.** A full pool drops the oldest; a large battle must not cost more and more.

## How ours is made

- `UWarEffects` hears of hits, deaths and landed shots and draws them with two pools: up to 4,096 puffs (fire, smoke, dust, drops, sparks) and 400 stains (blood, burnt, dent, light).
- The processor only starts a puff; its whole flight is computed on the graphics card. A stain multiplies the colour of the ground, so it keeps the light of the scene.
- Unreal's own tool is Niagara. It is better for rich single effects; joining many small bursts there needs Data Channels. We can use it later for large spells.
- Cost with 400 units fighting: 0.02 ms a frame of the game thread. Not measured with 1,600 units.

## Lessons from reference games

- **Age of Empires IV**: the studio kept blood out to stay at the low end of a Teen rating and expected players to add it by mods. Its store page still says "Mild Blood". In the trailers the force is in cannon flashes, smoke and walls that crumble.
- **StarCraft II**: four or five deaths for a normal unit, often by weapon; pieces fly with physics. Its team held artists back when an effect hid the match.
- **War for Westeros** (from the trailer; it is not released): wine-red stains, thicker where the fight lasted. Dragon fire is a thin jet that swells into a rolling cloud on the ground, about one second. Wildfire keeps burning in patches and lights the units.

## Common risks

- Effects that hide units, above all smoke and dust over a melee.
- Many see-through layers over each other: the usual cost of fire and smoke on the graphics card.
- A dark stain on dark ground is invisible; check on every ground of the map.

## Open questions for Warlords

None open. The owner decided on 2026-12-24 (Effects page, "Decided"): some blood by default with a choice in the pause menu, bodies for 30 seconds, no pieces, black blood for Daemons and green for spiders, buildings that burn and fall next.

## Sources

- [Age of Empires IV: destruction instead of blood](https://www.gamepressure.com/newsroom/age-of-empires-4-replaces-blood-and-violence-with-partial-world-d/z01546)
- [Age of Empires IV: readability first](https://www.gamepressure.com/newsroom/age-of-empires-4-takes-flak-for-visuals-devs-respond/z13167)
- [Age of Empires IV on Steam](https://store.steampowered.com/app/1466860)
- [StarCraft II: death animations](https://starcraft.fandom.com/wiki/Death_animations)
- [StarCraft II: ESRB rating](https://www.esrb.org/ratings/34048/starcraft-ii-legacy-of-the-void/)
- [StarCraft II: art design, GameSpot](https://www.gamespot.com/articles/blizzard-talks-starcraft-ii-art-design/1100-6171176/)
- [StarCraft II: what was given up for a fair match, Kotaku](https://kotaku.com/the-sacrifices-of-starcraft-ii-made-in-the-name-of-spor-5777029)
- [StarCraft II: black blood, PC Gamer](https://www.pcgamer.com/starcraft-ii-around-the-globe-now-with-black-blood)
- [StarCraft II: less blood in Germany, Tom's Hardware](https://www.tomshardware.com/news/blizzard-starcraft-diablo,8577.html)
- [War for Westeros on Steam](https://store.steampowered.com/app/2838950)
- [War for Westeros: interview, 80 Level](https://80.lv/articles/interview-how-war-for-westeros-turns-game-of-thrones-into-an-epic-rts)
- [Total War: Warhammer III blood pack](https://store.steampowered.com/app/1374300)
- [Unreal: Niagara Data Channels](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-data-channels-overview)
- [Unreal: Niagara scalability](https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-and-best-practices-for-niagara)
