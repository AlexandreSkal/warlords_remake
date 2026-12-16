# Progress

Handoff log for agents (Claude Code, Codex). Read this after `AGENTS.md` at
the start of every session; update it in the same commit as the change when
a task or milestone finishes. Newest entries first.

## Current state (2026-12-16)

- **GitHub origin** (2026-12-14): Warlords history is published at
  https://github.com/AlexandreSkal/warlords_remake. The gaming PC tracks
  `origin/main` and can push over SSH.
- **Reverse engineering of the reference game (WBC2)** is set up and most
  game data is extracted. Everything regenerates from `game-files/wbc2/`
  with the commands in `reverse-engineering/README.md`. Generated data lives
  in `reverse-engineering/extracted/` (gitignored, ~700 MB).
- **Hub** (`hub/`, Node, port 5173) runs as the systemd user service
  `warlords-hub` (enabled; starts with the owner's login session). It shows design content (`content/`) and
  the WBC2 reference tables with icons. Comments are saved as files in
  `content/feedback/`; Update starts a Codex headless run on the pending
  comments (T001, T075); changes are left uncommitted for the owner.
- Godot 4 selected for the prototype. Phase 1 separates C++ simulation from presentation. Verified on pc-gamer with `game/verify.sh`. Launch with `godot --path game`.
- **Multi-agent workflow:** profile-2 since 2026-12-14. Codex coordinates,
  implements and reviews. Claude works only in sessions the owner opens by
  hand (`agents/profiles/claude-manual.md`), never by automatic fallback. The
  systemd user timer `warlords-codex` on pc-gamer starts
  `agents/runner/codex-coordinator.sh` hourly from 18:25 to 04:25; it ends
  at 05:00 every day and at 100% of the Codex limit, then continues on the
  next run.
- **Tasks:** done: T001, T002, T005-T009, T011-T022, T024-T030, T033, T036-T080, T083.
  T082 in progress, then T081. Blocked after review: T085. T084 and T086–T088 await dependencies.
  Retired 2026-12-14 (owner): T003, T010, T023, T031, T032, T034, T035.
  The Hub redesign and reference pairing cleanup are live on pc-gamer.
  Phase 2 started. The prototype supports gathering four resources, constructing the Human base, recruiting units and fighting the red opponent. Humans have Peasant-only gathering and construction. The red camp funds its own Knights and Black Mages. Each Palace trains Peasants and sustains its team. Owned structures take typed damage. The 72x72 map allows 60 seconds before red advances. Five Palace levels unlock advanced troops for both camps. Advanced recruitment supports clicks and keys 2 through 5. The contextual command panel supports stances and formations. Groups of up to 400 use multiple ranks. Opposing formations can share aligned two-lane gates. Phase 3 has the clickable minimap and fog of war for both teams. Control groups, an idle Peasant finder and minimap orders complete Phase 3.

## Done (milestones)

| Commit | What |
|---|---|
| T055 | Verified clean build, missing-library diagnostics, reset and 1080p demo. |
| T083 | Verified the WBC2 Human base: eight buildings and eleven units with reference prices and requirements. Red grows through the same tree. The Shrine is gone. |
| T080 | Verified Human towers from the WBC2 data: automatic fire, attack orders and a garrison of four. First step of the full Human base. |
| T079 | Verified wider camera, up to the whole map, and single orders for 400 units. |
| T078 | Verified Shift chains of build, move, gather and attack commands. |
| T077 | Verified rally flags for Palaces, barracks and shrines. |
| T076 | Verified Shift-queued movement routes with destination dots. |
| T075 | Hub Update runs Codex in a sandbox limited to the design content. Claude is never started. |
| T074 | Verified control groups for units and buildings, the group bar, the idle Peasant finder and minimap orders. |
| T073 | Verified fog of war: three ground states, remembered buildings and a red camp that scouts instead of cheating. |
| T072 | Verified clickable minimap, battlefield markers and camera navigation. |
| T071 | Verified opposing 50-unit armies at diagonal and single-file gates, including a blocked destination. |
| T070 | Verified simultaneous and staggered 50v50 crossings, late orders and a gate battle. |
| T069 | Verified 100-unit movement and gate passage, 50v50 combat, AI progression, revised prices and wider camera. |
| T068 | Verified contextual commands, group health, aggressive and defensive stances, line and column movement. |
| T067 | Require mouse and keyboard coverage for every building, upgrade and recruit in the Godot economy suite. |
| T066 | Verified held mouse clicks and advanced recruitment shortcuts on desktop. |
| T065 | Verified Palace upgrades, four unlocked recruits, removal of the neutral tower and expanded 72x72 map. |
| T064 | Verified Palace training, early red recovery, Human armor and damage, structure health and elimination. |
| T063 | Verified paid worker recovery, eastern camp relocation and a longer opening. |
| T062 | Verified Human roles, worker-built sites, separate team resources and autonomous recruitment. |
| T061 | Verified timed enemy attacks, retargeting, victory, defeat, draw and restart. |
| T060 | Stocked deposits block movement and spawning. Depletion restores passage. |
| T059 | Verified gathering, construction, both recruitment queues and reserved worker access. |
| T058 | Verified basic combat, damage feedback, death and reset in the simulation and desktop demo. |
| T057 | Verified collision avoidance and formation movement across 100 group orders and desktop input. |
| T056 | Phase 2 desktop controls and fixed-point unit movement verified. |
| T050 | Godot desktop startup verified. |
| T051 | Standalone fixed ticks and replay tests passed. |
| T052 | Validated JSON scenario and atomic loading. |
| T053 | Verified original 3D placeholders at 1080p. |
| T054 | Godot renders the C++ simulation through GDExtension. |
| T049 | Selected Godot 4 and planned the prototype foundation. |
| 476e700 | T048 compared RTS engines and proposed a scale test. |
| T033 merge | Safe orphan pairing report, idempotent removal and HTTP Host allowlist |
| T045 merge | WBC2 palette, accessible contrast, navigation icons and Hub branding |
| T009 merge | Codex sign-in and read-only CLI execution verified on pc-gamer |
| T041 merge | WBC2 race catalog with tiered buildings, linked recruits and recovery instructions |
| T046 merge | Serve the six approved brand SVG previews at /brand/ |
| T044 merge | Standalone heraldic Hub logo, mark, favicon and three variants |
| T043 merge | Home dashboard with pending actions, milestones, ready tasks and game counts |
| T042 merge | Game UI wireframe, six draft HUD records and per-element comments |
| T040 merge | Persistent Game and Studio navigation tree, merged race list and category routes |
| T022 merge | Systems pages and pure model functions (combat, progression, spells) |
| T019 merge | Building page with levels; race tech tree with tier rules |
| T020 merge | Heroes and Magic pages (10 page types) |
| T030 merge | Hub shell follow-ups: shared batch rule, redirects from routes.js |
| T018 merge | Hub shell: Game/Studio nav, Home, Race and Unit pages, feedback inbox, 307 redirects |
| T017 merge | Content in the v2 layout; migration script rewrites feedback targets |
| T015 merge | app.js split into router, page modules and shared components |
| T016 merge | Content schema v2 and validator (`npm run validate-content`) |
| T028/T029 merge | Unit and building sounds in the WBC2 reference |
| T014 merge | 140/144 manual rows matched (titans), dedupe by file stem |
| T013 merge | Reference polish: matched manual rows keep pages, mine levels, comparison picker; Codex UTF-8 rule |
| T008 merge | Hub Playwright e2e suite (`npm run test:e2e`), isolated from the real Claude CLI |
| T005 merge | Hub "Game structure" section: 22 knowledge pages, sanitised Markdown, comments on headings |
| T011 merge | Hub task board `/tasks`: Todo by user, Working, Open on top; Closed collapsed |
| T002 merge | Reference dedupe: one unit per code, races from Building.cfg, 128/144 manual rows matched, building levels |
| T001 merge | Hub Update button runs Claude Code headless (scoped tools, timeout, cooldown, logs in `hub/logs/`) |
| — | Hub runs as systemd user service `warlords-hub` (`hub/systemd/`) |
| a465263 | `.RLE` sprite decoder; icons for units, buildings, spell schools, heroes in the Hub |
| 097706e | Combat rules from code (melee, missile, damage, armor); hero classes/races/abilities/skills/items; Hub fixes |
| 82d4a54 + 91c1ce6 | Hub first version (built by Codex on branch `hub`, reviewed and merged) |
| f5da3eb | Buildings (`.bui`), tech tree (`Building.cfg`), spells |
| 97af2b6 | `.xcr` archive format + substitution cipher, CHM manuals, unit records |
| 6ed1832 | Workspace: Ghidra 12.2 + REA (MCP `rea`), folder layout |

Findings are in `reverse-engineering/notes/*.md` (one file per topic).

## Waiting on the owner

1. Open the firewall so the Hub is reachable on the LAN (needs sudo):
   `sudo ufw allow from 192.168.68.0/24 to any port 5173 proto tcp`
   Then open http://192.168.68.70:5173.
2. Optional: scoped NOPASSWD sudoers for `ufw`, `pacman`, `loginctl`
   (command was given in chat; do not store passwords anywhere).
3. Enable linger so the Hub starts at boot without a login session:
   `sudo loginctl enable-linger asantos`

## Next steps (suggested order)

Handed over to Codex on 2026-12-15 (the owner is saving Claude tokens). Each
task file says what is left. Use the existing worktrees and branches:

1. **T082** leveled mines and the Hero: about two thirds done, first by owner
   decision (2026-12-16). It no longer waits for T081. Six files in `game/`
   hold conflict markers and two simulation suites fail. Branch
   `claude/T082-mines-hero`.
2. **T081** one more attempt allowed by the owner (2026-12-16), only for the two
   findings of review 3: protect hard-linked output files and fail on unreadable
   prefix directories. Branch `claude/T081-play-wbc2`.
3. **T085** blocked after review 3. Ground shooters need a reachable firing position against fliers above obstacles. Implementation remains on `claude/T085-eyrie-walls`.
4. **T084** Human research and the Market, after T082 and T085.
5. **T087** walking speed and sight of each unit, after T082 and T085.
6. **T086** mine razing and the stock cap, after T082.
7. **T088** special abilities (Terror, healing, spells), after T084 and T087.

After those: compare multiple match seeds and investigate unresolved missile modifiers.

Other backlog items

1. Resolve open RE points: `notes/combat.md` (÷4 condition, missile 1/6
   term, +0xa6 flags, per-unit bonus table) and `notes/heroes.md`
   (Command/Merchant formula conflict).
2. Show `combat.json` and `tech-tree.json` in the Hub (they are objects /
   nested, not flat tables).
3. Start Warlords' own design content (races, units, damage formulas) using
   the reference.
4. Blender MCP setup (not started).

## How to resume

1. Read `AGENTS.md`, then this file.
2. `git log --oneline -10` for recent changes.
3. For RE work, read the relevant `reverse-engineering/notes/*.md`.
4. For Hub work, read `hub/README.md`; run `npm test` in `hub/`.
