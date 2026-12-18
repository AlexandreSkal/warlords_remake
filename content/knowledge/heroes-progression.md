---
title: Heroes and RPG progression
area: Systems
order: 4
status: draft
sections: [/mechanics/progression]
---

## Summary

In an RTS with RPG elements, the hero is both a strong unit and the player's persistent investment. Progression has to pay off within one battle (levels, new skills, item drops) and across the campaign (carried-over levels, skills, items, retinue). The main design problem is keeping heroes clearly important while the army still decides most fights, and keeping power from compounding across missions until the campaign can't be tuned.

## Good practices

- **Write the XP curve as an explicit formula** and keep it in data. A rising requirement, for example "previous threshold + 100 × level", keeps early levels fast and late levels slow without hand-tuning each level.
- **Cap neutral-creep XP by hero level.** Clearing neutral camps should speed up early levels but should not be a path to the level cap. Enemy heroes and units should be the main XP source later on.
- **Give each stat one or two clear derived effects.** For example, STR adds HP and melee damage, DEX adds attack speed and armor, INT adds mana and spell power, and CHA adds command radius, aura strength or recruit cost. Players then read a stat point as a concrete change.
- **Make skill picks visible decisions.** Give one point per level from a small tree, with a big unlock at a fixed level that the player can plan toward.
- **Limit the inventory (about 6 slots) and show item quality and role visually.** Items should change how the hero plays, not just add numbers.
- **Make hero death cost tempo, not the run.** Revive at a building for resources and time, with a costlier instant option. In the campaign, "knocked out until the mission ends" avoids save-scumming.
- **Rescale or budget carried-over power in the campaign.** Choose one approach: cap the level per campaign chapter, scale enemy heroes to the player's level, or limit the retinue to a fixed slot count.
- **Level up during the battle, not only at the end.** Players should feel the payoff in the fight where they earned it.

## Lessons from reference games

- **Warcraft III:** max level 10, one skill point per level, 6 item slots, and an XP curve that grows by 100 × level. The Frozen Throne cut creep XP from 80% at level 1 down to 0% at level 5, which forced players to fight each other to reach high levels. Hero count is limited to 3, with extra heroes costing more, and a lone hero gets bonus XP, which keeps a one-hero strategy viable.
- **Warlords Battlecry III vs II:** the lead designer said heroes now gain levels during battle instead of after it. This is the core feedback-loop fix for a WBC-like design.
- **Warlords Battlecry II:** a player-created hero (race, class, stats, skills) and item chests dropped by beaten heroes drive the long-term hook. A retrospective notes that some races were clearly stronger, because balance was not a priority.
- **Dawn of War II:** squad leaders and the commander level up and equip wargear collected on missions. Leaders are knocked out rather than killed, which keeps the persistent investment safe without removing the tactical cost.
- **StarCraft II campaign:** mercenary "hero-like" units are limited per mission and come back in the next mission if they die. Upgrades bought between missions are deliberately not all affordable, so each one is a real choice.
- **SpellForce 3:** reviewers credit keeping both the RPG and RTS rules simple as what lets them coexist on one battlefield.

## Common risks

- **Snowballing:** a fed hero wins alone, so the army becomes irrelevant, or the losing player can never come back.
- **Campaign power creep:** heroes carried over at high level make later missions trivial, or force the enemy to scale so much that progression feels pointless.
- **Stat bloat:** too many stats with small effects that players can't parse.
- **Item power that rewards time spent, not skill,** which is a problem in multiplayer.
- **Losing a hero permanently near the end of a long campaign,** which leads to reloads and frustration.

## Open questions for Warlords

1. What is the level cap per battle and per campaign? Does the cap rise by chapter, or does the enemy scale?
2. What exactly does CHA do: aura radius, unit cost, retinue size, or morale? Is it worth a point compared with STR, DEX and INT?
3. Is there one hero per player, or several? If several, how do cost and XP sharing work?
4. Is hero death permanent in the campaign? Choose between permanent death, knocked out until the mission ends, or revival for a cost.
5. How many retinue (veteran unit) slots carry over between battles, and do those units level too?
6. Are items random drops, fixed rewards, or crafted? Is item power capped in multiplayer, or are items turned off there?
7. What is the target share of army value that one hero is worth at each stage of a match, for example 15% early and 30% late?

## Sources

- [Hero (Warcraft III) – Warcraft Wiki](https://warcraft.wiki.gg/wiki/Hero_unit)
- [Warlords Battlecry III Interview – GameBanshee](https://gamebanshee.com/r4h6)
- [Strategy with unique dynamics, in which character development was key (Warlords Battlecry 2 retrospective) – Gamepressure](https://www.gamepressure.com/newsroom/strategy-with-unique-dynamics-in-which-character-development-was/z97990)
- [Warhammer 40,000: Dawn of War II – Wikipedia](https://en.wikipedia.org/wiki/Warhammer_40,000:_Dawn_of_War_II)
- [Lead designer Dustin Browder on story and map design in StarCraft II – Game Informer](https://gameinformer.com/games/starcraft_ii_wings_of_liberty/b/pc/archive/2009/10/30/feature-lead-designer-dustin-browder-on-story-and-map-design-in-starcraft-ii)
- [GDC: The Blizzard Approach to Multiplayer Design – Game Developer](https://www.gamedeveloper.com/game-platforms/gdc-the-blizzard-approach-to-multiplayer-design)
