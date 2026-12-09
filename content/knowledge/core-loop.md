---
title: Core gameplay loop
area: Design
order: 2
status: draft
---

## Summary

The classic RTS loop is gather -> build/research -> train -> fight -> expand, with scouting feeding every decision. Warlords adds a second, interleaved RPG loop: hero fights/quests -> XP and items -> skill points -> stronger army (auras, spells, leadership) -> more map control. The design goal is that the two loops feed each other every minute, so neither feels like a detour. Pacing devices (speed bumps, defenses, expansion costs) shape how fast the loops accelerate.

## Good practices

- Define three nested loops with target durations: moment-to-moment (seconds: combat, spell casting, micro), match (minutes: economy, tech, expansion, hero growth), meta (campaign: persistent hero, unlocks).
- Make the hero's XP sources the same actions the RTS loop already wants: fighting near objectives, taking mines, clearing neutral guardians. Avoid parallel busywork.
- Use speed bumps the player can plan around (housing, tier-up costs, expansion costs) rather than hard limits imposed on them; players accept the former more readily.
- Keep the build-up phase short and give early points of interest (neutral camps, mines, shrines) so the first minutes contain decisions, not idle waiting.
- Offer more than one path to winning (military, economic, objective) so a lost fight is not automatically a lost game.
- Give a way to retreat and preserve forces; preserving a veteran hero is itself a loop decision.
- Prototype the loop early and instrument it: log resources, XP and army value over time per player to spot dead periods and snowballs.

## Lessons from reference games

- **Age of Empires**: expensive Age advancement plus town-center arrows and walls keep early matches back and forth, but critics note they make the opening slow to reward the player.
- **Command & Conquer**: few speed bumps, so early rushes can end matches in minutes; competitive play converged on a few safe builds.
- **Warcraft III**: neutral creeps give heroes XP and items and gate expansions, tying the RPG loop to map control; the original design earned gold mainly from creeps, which slowed play and was reworked.
- **Northgard**: rising colonization cost per new territory prevents early rushes and makes expansion pacing a resource; multiple victory types (fame, lore, trade) plus mid-game objectives force adaptation. The team built an internal tool logging resources, jobs and territory in real time to balance victory paths.
- **Company of Heroes 2**: territory and army destruction act as partly independent objectives, so a trailing player can still contest the map (homeostatic design).
- **StarCraft II**: Legacy of the Void shortened the opening and pushed earlier expansion to create more points of interest.

## Common risks

- Hero loop stalls the RTS loop: players park the army while hero-farming neutrals.
- Snowball from compounding sunk costs (lost workers, buildings, a dead hero's levels) makes games decided before mid-game.
- Dead time early in the match from long build-up.
- Unscoutable rushes: rushing is fine, unanswerable rushing is not.
- Two currencies of progress (army and hero) that reward the same player twice for one won fight.

## Open questions for Warlords

- Target match length for skirmish (15, 25, 40 min?) and how many hero levels fit in it.
- Where does hero XP come from: kills only, buildings/mines captured, quests, neutral camps? Do army units share XP?
- Is hero death a setback (respawn with cost) or a match-loss condition in some modes?
- Which speed bumps: housing/population, building tier levels, territory cost, or upkeep?
- Victory conditions beyond annihilation (capture points, artifacts, relic-type objectives)?
- Does the campaign meta loop (persistent hero) change skirmish balance, or are skirmish heroes normalized?

## Sources

- [The importance and challenge of speed bumps in RTS economies (Game Developer)](https://www.gamedeveloper.com/game-platforms/the-importance-and-challenge-of-speed-bumps-in-rts-economies)
- [The balance of power: progression and equilibrium in RTS games (Game Developer)](https://www.gamedeveloper.com/design/the-balance-of-power-progression-and-equilibrium-in-real-time-strategy-games)
- [Crafting the multiple victory states of the RTS Northgard (Game Developer)](https://gamedeveloper.com/design/crafting-the-multiple-victory-states-of-the-rts-i-northgard-i-)
- [Warcraft III evolution guide (Warcraft Wiki)](https://warcraft.wiki.gg/wiki/Warcraft_III_evolution_guide)
- [The importance of control over tactical outcomes in RTS design (Game Developer)](https://gamedeveloper.com/design/the-importance-of-control-over-tactical-outcomes-in-rts-design)
- [Interview: Bruce Shelley - The Mythology of Empires (Game Developer)](https://www.gamedeveloper.com/design/interview-bruce-shelley%2D%2D%2Dthe-mythology-of-empires)
