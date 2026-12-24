---
title: Audio and feedback
area: Player experience
order: 2
status: draft
---

## Summary

In an RTS, audio is an information channel first and atmosphere second. The player looks at one part of the map, so sound must report what happens elsewhere (base under attack, research done, hero down) and confirm every command instantly. Unit acknowledgements are heard dozens of times per match, so they define a race's personality and must not become irritating. Large battles create hundreds of simultaneous sound sources, so the mix needs priority, voice limits and ducking designed from the start. Music should follow game state (economy vs. battle) without fighting the gameplay cues.

## Good practices

- **Layered event taxonomy with priorities**: (1) critical alerts (base/hero under attack, defeat warnings), (2) player feedback (command acks, invalid action, not enough resources), (3) local combat (weapons, impacts, spells), (4) ambience and music. Higher tiers duck lower ones.
- **Alert rules**: cooldown per alert type and per map area, escalate only when it matters (do not shout "under attack" for one scout), always pair with a minimap ping and a "jump to last alert" key.
- **Command acknowledgements**: per unit type and race, separate sets for select / move / attack / ability; several variants each; no repeat of the same line twice in a row; one ack per command for a group, not one per unit. Optional repeated-click easter eggs add personality.
- **Voice and instance limits**: global and per-sound caps (e.g. max N sword clashes), kill finite sounds when inaudible, virtualise loops; aggregate large battles into crowd/battle beds instead of hundreds of individual hits.
- **Listener model**: place the listener on the camera focus point (ground under screen centre) with distance attenuation tuned to screen size, so off-screen fights are quiet but audible.
- **Distinct sonic signatures** per race, per damage type and per spell school, so players can identify threats without looking. Low-frequency for heavy units, sharp transients for incoming ranged fire.
- **Adaptive music** with at least calm/tension/battle states and per-race themes; transitions on bar boundaries; music volume drops under critical speech.
- **Middleware** (Wwise or FMOD) for priority, limits, RTPCs and mix snapshots; audio events triggered from the presentation layer, never from deterministic sim code paths that could differ.
- **Accessibility**: subtitles or text log for alerts, separate volume sliders for voice, alerts, music, effects.

## How units answer: four games compared (T267, 2026-12-24)

| | WBC2 | Age of Empires II DE | StarCraft II | War for Westeros |
|---|---|---|---|---|
| Who has a voice | Each unit type | Each civilisation; soldiers share it, villagers have their own, the knight has only effects | Each unit type | Heroes and factions, by the previews |
| Groups of lines | Select, order, ready, deathblow; heroes also spell, mana, conversion | Select, move, attack; "ready" is a sound without speech | Built, selected, annoyed, move, attack, under attack | Not known: the game is out in 2027 |
| Lines per group | Up to 4 (Dwarf Lord 4 + 4 + 1 + 1) | 3 for soldiers, 4 for most villagers | Not verified | Not known |
| Choice | By weight: 45, 35, 12, 8 of 100 | Even draw, about 33 each | Not verified | Not known |
| Move and attack apart | No, one "order" group | Yes, but some civilisations reuse the move lines | Yes: right click says "yes", attack-move says "attack" (players' report) | Not known |

How we know: WBC2 from its code (`FUN_00501b10` select, `FUN_00501ee0`
order, `FUN_00502790` deathblow) and files; AoE2 from the installed data file
(sounds 420, 421, 422, 301, 303); StarCraft II from community pages; War for
Westeros from previews only, which praise the voices of heroes and factions,
and one of which jokes that a hero's battle shout gets tiring.

WBC2 also keeps one clock for all voices: a new select or order line waits
until 91 ticks passed since the last one, a deathblow only 31. So one unit
speaks at a time, and quick clicking does not pile voices up. The rare fourth
line (8 in 100) is what keeps the set fresh.

### Rules proposed for Warlords (the owner decides)

1. Every unit type has its own voice. Common units: 3 select, 3 order,
   1 ready. Heroes: 4 select, 4 order, plus attack, ready, deathblow, and lines
   for spells and level up.
2. Attack is a group of its own, for heroes first. WBC2 has none.
3. Draw by weight as WBC2 does, and never the same line twice in a row.
4. One voice at a time for the player's own commands. A group answers with one
   unit: the hero if he is in it, else the most common type.
5. A line that is playing is not cut by another select. An order may cut a select.
6. Lines last 1 to 2 seconds. Only "ready" may be longer.
7. Clicking the same unit many times plays funny lines, as StarCraft does. Later.
8. Buildings answer with an effect (anvil, bellows, gate), not with speech, as
   in WBC2 and AoE2.
9. Voices are the player's own screen: 2D sound, same loudness for all units,
   never sent through the match rules or the network. In Unreal: one Sound
   Concurrency group with a limit of 1, and music lowered under the voice.

In Unreal since T282 (values: `content/mechanics/unit-voice.json`): rules 3, 4, 5
and 9, except the lowered music, as there is none yet. "Ready" is said when a unit
is trained or summoned; the hero comments what he converts; a last blow is told
only after 8 seconds without a voice. Not yet: attack lines (rule 2), spell and
mana lines, the smith's "build" and "can't build", rules 7 and 8.

### Making voices

Every unit gets its WBC2 lines with a slightly lower and bigger timbre, the
voice the owner chose on the Dwarf Lord (2026-12-24) after refusing voices
made from text as too human and flat. It is a step of the flow in the Hub, beside the
others. Development only: before a release the lines are acted again and rewritten. How
it works: `art/pipeline/voice/README.md`.

## Lessons from reference games

- **Age of Empires (1 and 2)**: immediate audio/visual acknowledgement on click helped hide lockstep command latency; players adapted to a consistent delay.
- **Warcraft III**: memorable per-unit acknowledgement sets (yes, attack, what, ready, warcry) plus hidden lines on repeated clicks became a defining identity feature; players note the number of lines per unit is small (3-5), so variety must come from writing quality.
- **Company of Heroes**: the original shipped tens of thousands of speech files; squads tell the player what is happening to them (e.g. pinned by a machine gun), making speech gameplay information. Company of Heroes 3 states the goal of enhancing awareness first while keeping a cinematic mix, with distinct cues such as a sharp crack for incoming infantry fire.
- **Halo Wars 2**: around 30,000 chatter lines report units under fire and by what enemy type, friendly losses and hero arrivals.
- **Age of Empires IV**: the music system was designed and built in pre-production, with an adaptive, largely live-recorded score and per-civilisation instrumentation.

## Common risks

- Alert fatigue: too many or too severe alerts, which players mute.
- Ack lines that become annoying after the hundredth repetition.
- Mud in large battles: masked critical cues, CPU and voice starvation.
- Music cues that mislead (battle music when no real threat).
- Recording large VO sets before unit roster and names are stable.

## Open questions for Warlords

1. Is there an announcer/advisor voice, and is it per race or neutral?
2. Do heroes have rich personal VO (lines on level up, kills, spell casts) and how many lines per hero?
3. Which languages are voiced at launch, and do races speak invented languages (cheaper localisation) or the player's language?
4. Wwise, FMOD, or the engine's built-in audio?
5. Music: adaptive stems per race or a shared adaptive score?
6. Budget for VO: number of units x lines x languages.

## Sources

- [Liquipedia: Marine quote groups](https://liquipedia.net/starcraft2/Marine_(Wings_of_Liberty_Campaign)) (read through a search result; the site refuses robots)
- [SC2Mapster: when "yes" and "attack" lines play](https://www.sc2mapster.com/forums/data/161598-solved-fire-on-the-move-without-turret/next)
- [Blizzard: the sounds of Koprulu, on "pissed" lines](https://news.blizzard.com/en-gb/starcraft/20722027)
- [Seasoned Gaming: War for Westeros preview](https://seasonedgaming.com/2026/08/26/preview-game-of-thrones-the-war-for-westeros/)
- [Gamereactor: War for Westeros hands-on](https://www.gamereactor.eu/game-of-thrones-war-for-westeros-hands-on-preview-putting-the-rts-in-westeros-1762073/) (read through a search result)
- [Unreal: Sound Concurrency reference](https://dev.epicgames.com/documentation/unreal-engine/sound-concurrency-reference-guide)
- [Bettner & Terrano, "1500 Archers on a 28.8" (Game Developer)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Company of Heroes 3: How Relic brings WWII to life through audio (Cosmocover press release)](https://www.cosmocover.com/newsroom/company-of-heroes-3-how-relic-brings-wwii-to-life-through-audio/)
- [Interview with John Tenant, Company of Heroes audio (PC Games, German)](https://www.pcgames.de/Company-of-Heroes-Opposing-Fronts-Spiel-20322/Specials/Interview-mit-John-Tenant-602998/)
- [The Sound Architect: Halo Wars 2 audio interview](https://thesoundarchitect.co.uk/?p=17154)
- [Audiokinetic blog: The music of Age of Empires IV](https://blog.audiokinetic.com/en/the-music-of-age-of-empires-iv/)
- [Audiokinetic: How to get a hold on your voices, optimising for CPU](https://www.audiokinetic.com/en/how-to-get-a-hold-on-your-voices-optimizing-for-cpu-part-1)
- [UX Collective: "Disruptive audio: when sound works against the game design goals"](https://uxdesign.cc/disruptive-audio-when-sound-works-against-the-game-design-goals-e134a9b2a117)
- [Blizzard forums: unit voices in Warcraft III Reforged](https://us.forums.blizzard.com/en/warcraft3/t/unit-voices-in-reforged/7465)
- [PC Gamer: favourite things strategy units say when clicked](https://pcgamer.com/whats-your-favorite-thing-a-unit-in-a-strategy-game-says-when-you-click-on-them)
