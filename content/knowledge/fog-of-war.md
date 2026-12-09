---
title: Fog of war and scouting
area: World
order: 2
status: draft
---

## Summary

Fog of war turns a game of perfect information into one of imperfect information. Knowledge becomes a resource that players spend units to gain and work to deny. Warlords has to decide how its fog looks and behaves, how heroes and spells interact with vision, and how the netcode enforces it. In a lockstep game every client holds all state, so map hacks are a structural risk.

## Good practices

- **Use the standard two layers.** Black shroud covers ground never seen, and grey fog shows terrain and buildings as last seen but hides live units. Information goes stale once vision leaves.
- **Make scouting a decision with costs.** Use cheap fast scouts, persistent vision points (towers, wards, outposts on regions), and scouting spells. Reward keeping vision over time, not only the first look.
- **Give units distinct sight radii** and use terrain (high ground, forest, line of sight) so position matters. Ambushes and flanks only work when vision is limited.
- **Give heroes vision tools.** Examples: a reveal or scout spell, CHA or a skill affecting sight radius, items granting true sight. Make sure hidden information can be countered, for example detection against invisibility.
- **Show "last seen" ghosts** for buildings and the enemy hero's last known position, with a timestamp if the UI allows.
- **Decide the cheat model early.** Lockstep sends all inputs to all clients, so fog becomes a rendering choice and is vulnerable to memory-reading map hacks. A server-authoritative model can withhold hidden state, but costs bandwidth and server infrastructure.
- **Make fog an AI feature too.** The skirmish AI should respect fog, or at least scout, so it doesn't feel like it cheats.

## Lessons from reference games

- **StarCraft (via Wayward Strategy analysis):** early scouting is what lets a player shut down a rush. Without fog the opening game would collapse.
- **Company of Heroes:** flanking and ambush play depends on hidden positions plus terrain cover.
- **Wargame:** hides even your own units' exact sight range, which adds uncertainty. Games such as Offworld Trading Company drop fog entirely and rely on economic bluffing. Fog is a choice, not a requirement.
- **League of Legends / VALORANT (Riot):** the server withholds enemy positions until a client needs to display them. This is the strongest anti-wallhack approach, used in non-lockstep architectures.
- **RTS map-hack research (Kartograph, IEEE S&P 2011):** a passive memory-reading tool revealed the map in many RTS titles without being detectable. In lockstep, a client-side fog alone does not protect hidden information.
- **Heroes of Might and Magic III:** adventure-map spells such as viewing air or earth turn scouting into a hero skill, a model for a Warlords campaign map.

## Common risks

- Information so scarce that counter-picking is blind guessing, which players experience as random losses.
- Map hacks ruining competitive play in a lockstep build.
- A reveal-everything spell that makes the fog meaningless.
- Fog costing too much on the GPU or CPU with many units. Visibility updates should be incremental or grid-based.
- An AI that visibly ignores fog.

## Open questions for Warlords

1. Lockstep (cheap bandwidth, map hack risk) or server-authoritative (withholding fog, higher cost)? This also depends on the engine.
2. Does the fog return after exploration (true fog) or only a shroud (explore once)? Should campaign maps differ from multiplayer?
3. Which hero stat or skill affects vision: none, CHA, a scouting skill, or items?
4. Does an invisibility and detection pair exist, and which races or schools get it?
5. Is there fog on the campaign region map, and how is it lifted (scouts, spells, owning neighbours)?
6. Does the AI play fair with fog at all difficulty levels, or does it cheat at higher ones?
7. Should vision be shared between team allies always, as an option, or never?

## Sources

- [Battlefield uncertainty and fog of war – Wayward Strategy](https://waywardstrategy.com/2015/01/30/battlefield-uncertainty-and-fog-of-war/)
- [Fog of war – Liquipedia StarCraft II](https://liquipedia.net/starcraft2/Fog_of_war)
- [Demolishing Wallhacks with VALORANT's Fog of War – Riot Games Technology](https://technology.riotgames.com/node/108)
- [Kartograph map-hacking paper – IEEE S&P 2011 (PDF)](https://www.ieee-security.org/TC/SP2011/PAPERS/2011/paper032.pdf)
- [Fog of war design pattern – VU Amsterdam](https://math.vu.nl/~eliens/media/pattern-fogofwar.html)
- [Heroes 3 HD Edition: Magic (adventure map spells) – Gamepressure](https://www.gamepressure.com/heroes3hd/magic/z2736b)
