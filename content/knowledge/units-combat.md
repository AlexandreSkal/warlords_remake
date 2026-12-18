---
title: Units and combat
area: Systems
order: 3
status: draft
sections: [/mechanics/combat]
---

## Summary

Warlords' combat uses damage types (piercing, crushing, slashing, fire, magic, plus possibly cold/electric) against matching armor values. That creates counters (rock-paper-scissors) as long as the interactions are readable. Counters should be strong enough to make composition matter, soft enough early that small armies are not decided by a single unit choice. Control over outcomes comes from composition, positioning, micro and the ability to retreat; heroes add a skill-and-spell layer on top.

## Good practices

- Keep the damage x armor matrix small and visible: each unit shows its damage type and per-type armor in the UI and tooltips; effects/sounds signal "resisted" hits.
- Prefer per-type armor values (percentage reduction per damage type) over a hidden multiplier table; players reason better about "70% piercing resist" than memorized charts.
- Use soft counters early and harder counters (roughly 2:1 or better cost efficiency) later, so early matchups do not feel decided by one choice.
- Avoid "rock vs rock" fights where neither side can hurt the other, and avoid generalist units that are good against everything.
- Every strong ability, hero spell or elite unit needs a visible answer and warning (Pardo's rule against superweapons).
- Give magic/fire damage a defined niche (e.g. bypasses physical armor but costs crystal or mana) so it does not become the universal answer.
- Build a combat simulator early: run unit-vs-unit fights from data tables to check cost efficiency before playtests.
- Tune for both audiences: the Age of Empires team deliberately set different counter strengths for casual vs. expert expectations.
- Support retreat/preservation; veteran units and heroes make losses meaningful and retreat valuable.
- Unit silhouettes must signal role and armor class at a glance.

## Lessons from reference games

- **Warcraft III**: attack types vs. armor types via a multiplier table (e.g. pierce double vs. light, low vs. fortified); a dedicated hero attack/armor type keeps heroes useful against most targets. Powerful but opaque: players must memorize it.
- **Warlords Battlecry II**: armor reported by players as a percentage reduction based on armor value, per damage type, which is more intuitive than multipliers.
- **Command & Conquer 3**: hard counters such as flame units vs. infantry are readable because effects show the mismatch (shells visibly missing infantry). C&C's well-rounded medium tank is cited as the generalist problem.
- **Age of Kings**: an in-game unit-combat comparison tool replaced guesswork in balancing; unique units still followed the shared counter system.
- **Company of Heroes / Dawn of War**: squads take partial losses, morale and a retreat button give tactical control without high APM.
- **StarCraft II**: high-APM micro creates skill expression but a high skill floor; Blizzard later simplified some fiddly macro mechanics.
- **SpellForce 3**: keeps both RPG and RTS systems simple so heroes and armies can share the battlefield without overload.

## Common risks

- Too many damage types (6+) with small differences: invisible depth, balance burden.
- Hero dominance: a high-level hero with magic damage ignores the armor system.
- Ranged pierce becoming universally best because it is safe; melee needs pathing and engagement support.
- Pathfinding and unit AI weaknesses (AoE 1's main post-launch complaint) undermining combat design.
- APM overload: hero spells + army micro + economy for one player.

## Open questions for Warlords

- Final damage-type list: keep piercing/crushing/slashing/fire/magic only, or add cold/electric/poison?
- Armor model: per-type percentage resist, flat reduction, or multiplier table?
- Do hero skills and items modify damage type (e.g. convert to fire) or only add stats?
- Hero vs. army power curve: at max level, how many average units should a hero beat alone?
- Does the hero give army-wide effects (leadership radius, morale, auras), and how large?
- Counter strength early vs. late game; are there hard counters at all at tier 1?
- Squads or single units; is there a morale or retreat mechanic?

## Sources

- [In defense of hard counters in real-time strategy games (Game Developer)](https://www.gamedeveloper.com/design/in-defense-of-hard-counters-in-real-time-strategy-games)
- [Warcraft III armor and attack types (Warcraft Wiki)](https://warcraft.wiki.gg/wiki/Warcraft_III_armor_and_attack_types)
- [Warcraft III armor and weapon types (classic Battle.net)](https://classic.battle.net/war3/basics/armorandweapontypes.shtml)
- [The importance of control over tactical outcomes in RTS design (Game Developer)](https://gamedeveloper.com/design/the-importance-of-control-over-tactical-outcomes-in-rts-design)
- [GCDC: Age of Empires - The Retrospective (Game Developer)](https://www.gamedeveloper.com/game-platforms/gcdc-i-age-of-empires-i-the-retrospective)
- [Postmortem: Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [GDC: The Blizzard Approach to Multiplayer Design (Game Developer)](https://www.gamedeveloper.com/game-platforms/gdc-the-blizzard-approach-to-multiplayer-design)
- [How does armor work - Warlords Battlecry series (GOG forum)](https://www.gog.com/forum/warlords_battlecry_series/how_does_armor_work)
- [SpellForce 3 review (PC Gamer)](https://pcgamer.com/spellforce-3-review)
