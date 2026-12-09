---
title: "Multiplayer: lockstep and replays"
area: Engineering
order: 2
status: draft
---

## Summary

Almost every classic RTS (Age of Empires, StarCraft, Warcraft III, Supreme Commander, Stormgate) uses **deterministic lockstep**: peers exchange only player commands, every machine runs the identical simulation, and a replay is just the initial settings plus the command log. Bandwidth is independent of unit count, which is why it scales to thousands of units. The price is strict determinism, input latency, "as slow as the slowest machine", and painful desync debugging. The main alternative is server-authoritative state streaming (Planetary Annihilation), which costs bandwidth and servers but gives reconnects, join-in-progress and seekable replays.

## Good practices

- **Schedule commands into the future.** Commands issued in turn N execute in N+2 (AoE). Supreme Commander scheduled a couple of sim ticks ahead with an offset derived from measured latency.
- **Adaptive turn length.** AoE measured each client's sustainable frame rate and worst ping, then set turn length per turn: raise fast when latency spikes, lower slowly. Consistent latency feels better than low-but-jittery latency.
- **Hide latency in presentation:** play the acknowledgement sound/animation and show the move marker immediately; the unit moves when the command executes.
- **Checksum the sim state** periodically (e.g. every second, or every N ticks) and compare across peers. On mismatch, dump full state and command logs from all peers.
- **Desync tooling from day one:** per-system checksums (units, pathing, RNG, economy), sync logging macros that compile out of release builds and are toggleable by config, and a tool to diff two state dumps.
- **Validate commands on send and on execute** - the target may be dead by the time the command runs.
- **Replays = seed + settings + build version + command stream.** Store the build/data hash; old replays only play on the matching version unless you keep old sim versions.
- **Drop-in resilience:** plan for save-and-resume or state transfer for reconnecting players; many lockstep games never supported reconnection.
- Consider rollback (Stormgate) only once lockstep is solid: it requires cheap full-state snapshots and re-simulation.

## Lessons from reference games

- **Age of Empires (1500 Archers paper):** syncing per-unit state would have capped the game at about 250 moving units on a 28.8k modem; command-only lockstep allowed 1500. ~200 ms turns; players tolerated ~250 ms latency unnoticed, 250-500 ms playable, >500 ms noticeable. Players issued a command every 1.5-2 s, bursts of 3-4/s in battle. Desyncs surfaced far from their cause; they debugged with 50 MB traces. Recorded games in AoE2 became the main way to share bug repros.
- **Age of Empires postmortem:** testing happened on LAN/T1, not the modems players used; the AI's command bursts were not considered in load metering.
- **Supreme Commander / Demigod:** no desync recovery - a mismatch ended the game; rare desyncs hit about 5% of long games before being fixed.
- **Planetary Annihilation:** rejected lockstep because laptops would slow everyone down; server streams "curves" (keyframed values), so idle units cost no bandwidth, and ChronoCam lets players rewind and view replays from the same data. Cost: ~1 Mbit/player, servers, and replays broken by protocol changes.
- **StarCraft II:** replays store only events; the map data must be present to play one back, and the format is versioned per build (Blizzard publishes s2protocol to decode it).
- **League of Legends (Riot):** made a client-server game deterministic after the fact to replay server sessions; required a unified clock and a long campaign hunting divergences.

## Common risks

- Any non-determinism: float differences, uninitialised memory, iteration over hash maps, sim RNG used by UI/loading code (AoE2 DE patched an RNG call on the loading screen that desynced players).
- AI players running on one machine only, or using non-deterministic data.
- Replays breaking with every balance patch.
- Host advantage and cheating (lockstep is maphack-prone because every client has full state).

## Open questions for Warlords

1. **Lockstep vs server-authoritative vs rollback?** Lockstep is the default for an AoE-like with hundreds of units; decide whether join-in-progress/reconnect is a requirement.
2. **Is multiplayer in scope for v1 at all?** Even if not, keep the sim lockstep-ready so replays and tests work.
3. **Peer-to-peer or relay server?** NAT traversal and host migration vs hosting costs.
4. **Replay compatibility policy:** keep old sim builds, or accept that replays break on patch?
5. **Checksum frequency and granularity** (per tick in debug, per second in release?).
6. **Do AI opponents run on all peers** (deterministic) or on the host as command-issuing players?

## Sources

- [1500 Archers on a 28.8: Network Programming in Age of Empires and Beyond (Bettner & Terrano)](https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond)
- [Synchronous RTS Engines and a Tale of Desyncs (Forrest Smith)](https://www.gamedeveloper.com/design/opinion-synchronous-rts-engines-and-a-tale-of-desyncs)
- [Synchronous RTS Engines 2: Sync Harder (Forrest Smith)](https://www.forrestthewoods.com/blog/synchronous_rts_engines_2_sync_harder/)
- [The Tech of Planetary Annihilation: ChronoCam](https://www.forrestthewoods.com/blog/tech_of_planetary_annihilation_chrono_cam/)
- [Deterministic Lockstep (Gaffer on Games)](https://gafferongames.com/post/deterministic_lockstep/)
- [Postmortem: Ensemble's Age of Empires](https://www.gamedeveloper.com/game-platforms/the-game-developer-archives-postmortem-ensemble-s-age-of-empires-)
- [openage: AoE2 networking structure (reverse engineering notes)](https://simonsan.github.io/openage-webdocs/sphinx/doc/reverse_engineering/networking/01-general.html)
- [Blizzard s2protocol (StarCraft II replay decoder)](https://www.github.com/Blizzard/s2protocol)
- [Determinism in League of Legends: Fixing Divergences (Riot)](https://technology.riotgames.com/node/84)
- [Stormgate rollback netcode (PC Gamer)](https://www.pcgamer.com/an-upcoming-rts-will-incorporate-the-rollback-tech-that-took-fighting-games-by-storm/)
