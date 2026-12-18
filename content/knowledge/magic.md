---
title: Magic and spells
area: Systems
order: 5
status: draft
sections: [/mechanics/progression]
---

## Summary

Magic gives heroes and casters their identity and creates the battle's most dramatic moments. It is also the easiest system to break. In a WBC-style design, a school (for example Fire, Necromancy or Healing) is learned through hero skills, and mastery levels open stronger spells or upgrade existing ones. The goals are readable effects, spells that always have an answer, and schools that are worth using in every phase of a match.

## Good practices

- **Give each school a clear role and a weakness.** Examples: damage, control, support, summoning, map utility. Give each school some spells across several roles, but let one role dominate.
- **Make mastery change the shape of a spell, not only its numbers.** For example, single target becomes an area, or the duration doubles. Players notice a new behaviour far more than a +10%.
- **Use a few resources, consistently.** Use mana plus a cooldown per spell. Keep a separate "ultimate" gate (a high skill level or a long cooldown) for game-changing spells.
- **No superweapons without counterplay.** Big spells need a visible wind-up, a cast range, or a counter-spell so an alert opponent can respond.
- **Prefer reusable powers on long cooldowns to single-use ones.** Players hoard single-use powers and often never cast them.
- **Include non-combat and map spells** (scouting, teleporting, terrain) so caster heroes have roles beyond burst damage. These spells also interact with fog of war.
- **Use one spell-power formula driven by INT,** such as base + k × INT, with per-spell coefficients in data. Then every spell responds to the hero's stats in the same way.
- **Make effects readable at RTS zoom.** Give each school a distinct colour and silhouette, cap how many screen-filling effects can overlap, and show clear area-of-effect markers before an area spell lands.

## Lessons from reference games

- **Heroes of Might and Magic III:** four elemental schools. Mastery either turns a spell into a mass cast on all allies or enemies, or strengthens it. Spell damage is a simple linear function of the hero's Power stat. Separate adventure-map spells (flying, town portal, revealing the map) give magic a strategic layer.
- **Age of Mythology vs Retold:** the original made each god power single-use. The remake's designers said players saved them for the perfect moment, so matches often ended with the power unused. Retold made the powers rechargeable, with weaker tiers recharging faster.
- **Age of Mythology (technical):** designers said the original's limits were partly technical, because several map-wide effects at once could overwhelm the hardware. Budget VFX and simulation cost per spell early.
- **Blizzard (Pardo, GDC):** powerful abilities must be answerable. The Ghost nuke gave the opponent several chances to react. Each option should also feel strong on its own terms rather than being tuned down to mediocrity.
- **Warlords Battlecry series:** heroes learn spell schools through skills. The WBC III interview describes how the hero system changed from II and is a useful baseline for a mastery ladder.

## Common risks

- One school is strictly better, for example damage outscaling everything else, so all players converge on it.
- Area damage that deletes clumped armies with no counterplay, which kills large-army play.
- Healing and resurrection stacking so that attrition never happens.
- Unreadable effect spam in big fights. Spells that are only tuned in 1v1 break in campaign scripts or team play.
- Mass control effects (stun, sleep) that remove the opponent's agency for long stretches.

## Open questions for Warlords

1. How many schools at launch, and are any restricted by race or class? Are any shared by all races?
2. How many mastery levels per school, and what qualitative change happens at each one?
3. Do non-hero units cast spells, or is magic only for heroes? This shapes the balance between hero and army.
4. Mana only, cooldown only, or both? Does CHA or INT affect mana regeneration?
5. Is there a counter-magic mechanic (dispel, magic resistance, anti-magic units), and which races get it?
6. Should spells that affect the campaign map (scouting, movement, weather) exist outside battles?
7. What VFX budget per spell, and how many large effects can play at once (performance budget)?

## Sources

- [Heroes 3 HD Edition: Magic – Gamepressure guide](https://www.gamepressure.com/heroes3hd/magic/z2736b)
- [Beyond a Remake – How Age of Mythology: Retold Revives and Retools a Beloved Classic – Xbox Wire](https://news.xbox.com/en-us/2024/08/20/beyond-a-remake-how-age-of-mythology-retold-revives-and-retools-a-beloved-classic/)
- [Age of Mythology Retold interview – Windows Central](https://www.windowscentral.com/gaming/xbox/age-of-mythology-retold-interview-aug-2024)
- [GDC: The Blizzard Approach to Multiplayer Design – Game Developer](https://www.gamedeveloper.com/game-platforms/gdc-the-blizzard-approach-to-multiplayer-design)
- [Warlords Battlecry III Interview – GameBanshee](https://gamebanshee.com/r4h6)
