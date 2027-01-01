# Warlords

RTS game project, created from scratch on this gaming PC (CachyOS) at
`/home/asantos/Projects/warlords`. Work happens here over SSH (alias
`pc-gamer`) because the project uses Blender and MCP servers on this machine.

Reply in Portuguese, short and direct. Folder names, code, docs and notes in
the project are in English.

## Start of every session

1. Read this file, then `PROGRESS.md` (current state, next steps, pending
   items). Do not rely on earlier conversation context.
2. Check `git log --oneline -10` and `git status`.
3. Combat quality is open (T708). Before unit, rig, movement or combat work, read content/playtests/2026-12-30-combat-lab.md (Hub → Playtests → Combat lab). Check both crowding and passive ranks.

## Work profile and task flow

Active work profile: **profile-2** (`agents/profiles/profile-2.md`):
Codex is the default and coordinates, implements and reviews. The owner may
open a Claude session by hand when Codex runs out of tokens; it then follows
`agents/profiles/claude-manual.md`. **Never switch agents automatically**: no
agent, script, hook or schedule may start Claude (owner, 2026-12-15). The one
exception is the owner pressing a Flow button in the Hub (owner, 2026-12-23), also the
one for a whole race, after which the Hub opens its chats one by one (T654;
"Runs from the Hub" in `claude-manual.md`). The runner is
`agents/runner/codex-coordinator.sh`, started on pc-gamer by the systemd user
timer `warlords-codex` (units in `agents/runner/systemd/`).
Every owner request becomes a task file in `tasks/` before work starts. Its number,
branch and worktree come from `agents/new-task.sh` ("Task numbers" in `agents/README.md`), never by looking.
When a task is `done`, merged and pushed, clean it with `agents/finish-task.py T<n>` (owner, 2026-12-30; "When a task is done" there).
Other worktrees: `agents/add-worktree.sh`, never `git worktree add` (25 MB instead of 8.5 GB, T661).

- Tasks live in `tasks/` (one file each, from `tasks/TEMPLATE.md`); the
  flow, statuses and parallel-work rules are in `agents/README.md`.
- Code changes follow the TDD skill (`home-repo-tdd`, installed per user
  from the home repo).
- To change who codes and who reviews, add a profile and change the line
  above.

## Commits and progress log

- Commit after every logical change once it is verified (tests or a direct
  check). Do not batch unrelated work; do not leave verified work uncommitted.
- In the same commit, update `PROGRESS.md` when a task or milestone finishes:
  state, the milestone row, next steps, pending items.
- Update this file when a new tool, feature, folder or milestone changes how
  the project is organised. Day-to-day detail goes to `PROGRESS.md`.
- Commit messages: what changed and why; end with the attribution trailer
  of the agent that did the work.
- After merging anything that touches `unreal/WarlordsSpike/Source` or the
  `content/` it reads into `main`, build and test in the primary checkout with
  `unreal/scripts/build_and_test.sh Warlords.Game` (close its Unreal first;
  never close the owner's). Worktree builds do not update it.
- GitHub origin: https://github.com/AlexandreSkal/warlords_remake.
  Push at every milestone.

## Milestones
The first prototype, in Godot 4 (T049-T122), was removed on 2026-12-25 (T144).
Its last commit is the tag `godot-final`; `tasks/T144-retire-godot.md` lists
what it had and where to read it (`git show godot-final:game/README.md`). Its C++ rules, `simulation/`, are only there too (T473).

- Reverse-engineering workspace (Ghidra + REA) — done
- AoE2 DE reference (T116): read-only extraction from the Steam install into
  `reverse-engineering/extracted/aoe2/` — done
- WBC2 data extraction: archives, units, buildings, spells, heroes, combat,
  sprites — done (open points in the notes)
- Hub v1 with reference data and file-based feedback — done
- Hub Update button → Codex headless (T001, T075) — done
- Blender MCP (T132): configured in `.mcp.json`, used with a Blender the owner opens; scripts stay the source of truth — done
- The game in Unreal Engine 5.9 (T248 on) — in progress, see `PROGRESS.md`

## Structure

- `PROGRESS.md`: handoff log (read first).
- `art/pipeline/`: unit art standard concept → Tripo → Blender → Unreal (T128), pilot notes, Blender preview tools; `skeletons/humanoid.json` is the skeleton every humanoid unit shares (T168); `mocap/` holds free motion capture for it, with licenses (T182).
- `content/art/<race>/style.json`: the look of a race (body, colours, rules), shown on its Hub page; `art-cli.js style <race>` prints it with the approved units to attach (T159). `face` and `sources` in it say what makes a face of that race and where it comes from: needed before any concept or portrait (T601).
- `content/art/<race>/reference.json`: pictures, background and base prompt of a race, page `/races/<race>/reference` (T602). Every prompt for a race starts with `art-cli.js prompt <race>`, which needs the owner's approval; "Reference first" in `art/pipeline/README.md`. `art/pipeline/styles/<race>.md`: runes, units and prompt, read before any concept prompt (T135). WBC2 reference sheets: `reverse-engineering/scripts/build_reference_sheets.py`.
- `art/concepts/<race>/`: original modeling reference sheets named by unit ID; new units use `<race>/<unit-id>/vNNN/` (see `art/pipeline/`).
- `art/concepts/dwarves/citadel/`: scale guide for buildings, seen by the game camera (T171), and the prompt of the Citadel options.
- `art/concepts/forest-tower/tripo/`: building references sorted by input mode, with separate inspection views.
- `art/concepts/common/solid.py`: materials and shapes for Blender solids of the common buildings, used first by the Gold Mine (T342).
- `art/models/<race>/<unit>/`: editable Blender models, render previews and modeling notes.
- `art/models/humans/buildings/`: the buildings of the Humans as Blender solids written by script, without Tripo (T607); their concepts and the
  scripts that publish them: `art/concepts/humans/buildings/`. "Buildings of the Humans" in `unreal/NOTES.md`.
- `art/models/orcs/buildings/`: the same for the Orcs (T667): `kit/README.md` first, one `<building>.py` each; published by `art/concepts/orcs/buildings/publish.sh`.
- `art/models/high-elves/buildings/`: the same for the High Elves (T704), base of the towers, range and tree of the other elves; published by `art/concepts/high-elves/buildings/publish.sh`. Their wall is `art/models/common/walls/elf.py`.
- `art/models/humans/kit/`: join, rig, clips, check and publishing shared by the Humans; one `rig/unit.py` of measures for each unit (T607).
  Riders: `horse.py`, `ride.py`, `ride_clips.py`, `ride_verify.py`; without a rider `mount.py`; beasts that fly `fly.py`, `fly_clips.py`, `fly_verify.py` (T703); `make_gear.py` for loose gear, `check_rig.py` for a pose test.
- `art/models/world/etheria/`: the campaign map as 3D terrain, the one of WBC2 grown inside its own mountains (T618); plan in `plan.py`.
- `content/world/etheria.json`: the 117 provinces of the campaign: owner, neighbours, bonus, idea of each stage (T628), page `/world/provinces`.
  Edit it by hand; after a change of the map `art/models/world/etheria/provinces.py` fills the map fields again.
  Beside it in `etheria/`: the picture, `borders.json` (shapes and borders as lines, T636) and `regions.png`.
  `etheria/war/`: the war map, castles, banners and sword shown there (T644), made by `art/models/world/etheria/war.py`.
  The game shows the same map as its campaign (T659): `Game/Campaign/` in Unreal, values in `etheria/campaign.json`.
  `etheria/atlas/`: the same for the new map of tiles rendered beforehand (T716, key M on the campaign map); made by
  `art/models/world/etheria/atlas/` (`README.md` there), its tiles lie in `~/Projects/warlords-media/world/etheria/atlas/`.
- `content/world/maps/<id>/map.json`: one page for each map of the game (T715), with its pictures, at `/world` in the Hub. Every map of
  `content/test-layouts.json` needs one. A task with `map` in its `area` is listed there while it is open.
- `content/art/shared-parts.json`: what units and buildings share across civilizations (one horse, one skeleton, one Eyrie), page
  `/production/shared-parts` (T645). `art-cli.js step` prints it as `REUSE`: read it before any concept, model or rig.
- `content/art/<race>/<unit>/art.json`: versioned unit art (concept, views, model, rig, animation) shown in the Hub at `/production/art` (T129). Heavy files (video, GLB, FBX, blend) live outside git in `~/Projects/warlords-media/`; agents add versions with `node hub/server/art-cli.js`.
- `/production/art/<race>/<unit>/motion` in the Hub: two versions of a movement side by side in 3D at the speed of the match (T727), to check clips before Unreal.
- `content/voice/recipe.json`: the timbre every unit voice gets (T267). "Make the voice" in the Hub, or `node hub/server/voice-cli.js`; read `art/pipeline/voice/README.md`. The lines are the art slot `voice/lines`.
- `buildingStyles` in `content/art/<race>/style.json`: the styles (skins) a base can have; the same building in another style is art of its own (T369). `gameStyle` there is the one the match shows (T419).
- `heroBodies` in the same file: the bodies and portraits a player can choose for the hero, looks only (T598).
- `content/heroes/items/`: pictures of the artifacts of the heroes (T641; the game and its values: `content/mechanics/hero-items.json`, T731), page `/heroes/items`; drawn from `art/concepts/hero-items/`.
- `content/art/building-standard.json`: the eight art steps of buildings (T173); see "Buildings" in `art/pipeline/README.md`.
- `content/art/ui/<screen>/`: the screens of the game (T538), with options, versions and approval in the Hub at `/game/ui`; steps in `content/art/screen-standard.json`, drawn from `art/concepts/ui/`.
- `content/art/<race>/hud-panels/`: the pictures behind the panels of the match, one set for each civilization, same steps and page (T551).
- `reverse-engineering/`: study of the reference game Warlords Battlecry 2
  (WBC2). `README.md` (toolchain, rebuild commands), `notes/` (findings),
  `scripts/` (extractors + tests), `transcribed/` (hand transcriptions,
  versioned), `extracted/` and `ghidra-projects/` (generated, gitignored).
- `game-files/wbc2/`: copy of the game (gitignored; never edit the original
  in `~/Games/Heroic/Warlords Battlecry 2`).
- `content/ui/`: the only HUD, built from the design `ui/match-hud` (T543): places and keys in `layout.json`,
  pictures in `art/`, drawn by `make_ui_art.py`, letters in `fonts/`. The Unreal game reads them.
  `art/panels/<race>/`: the panels of a player of that civilization, made by `make_panel_art.py <race>` from its approved `hud-panels` (T554).
  `pictures/`: units and buildings on the cards, painted with one place for each class (T587) or from their 3D models (T533); "The picture on the cards" in `art/pipeline/README.md`.
  `pictures/<race>/`: the upgrades of a building, WBC2's painted again without an approval first (T553); "The pictures of the
  upgrades" in `art/pipeline/README.md`, page `/production/upgrades`, `node hub/server/upgrade-cli.js list <race>`.
  `upgrade-drawings/`: the drawings races share, for buildings without art yet (T625).
- `unreal/`: Unreal Engine 5.9 project (`WarlordsSpike/`), its scripts and
  captures; read `unreal/NOTES.md` first. `Content/` and `SourceArt/` are not
  in git: the scripts rebuild them. `unreal/units/*.json`: one light unit each,
  imported by `scripts/ue/import_light_unit.py` (T177); buildings by
  `scripts/ue/import_building.py` (T199), mines by `import_mine.py` (T381), walls by `import_walls.py` (T592). What a destroyed building leaves: `scripts/blender/make_rubble.py`, for every new building (T452). Tests: `unreal/scripts/build_and_test.sh`.
  The match itself (rules, economy, buildings, combat, screen) is C++ in
  `Source/WarlordsSpike/Game/`; read its `README.md` first (T252). Values come
  from `content/`.
- `~/Roms/warlords-backup/`: daily copy of `~/Projects/warlords-media/` on the second disk (T661), "Backup of the media" in `agents/README.md`.
- `~/Projects/warlords-media/matches/`: a record of every match (T279), shown in the Hub at
  `/production/matches`; `node hub/server/match-cli.js` prints them, `unreal/scripts/play_matches.sh 10`
  lets computers play a batch without a window. How to read one: "Matches" in `hub/README.md`.
- `content/mechanics-map/`: every WBC2 mechanic and attribute by segment, our decision and its
  state in Unreal, shown in the Hub at `/game/mechanics` (T250). Update the
  `unreal` state with the code; only the owner closes an `open` card.
- `content/test-layouts.json`: what the start menu of the Unreal game offers (T330): maps and
  layouts with rules switched off for tests; "Army against army" is the bench to try combat (T710), with armies saved by name (T720, `Saved/BenchArmies.json`). `L_Terrains` has every ground of the game on one map (T663). Those the owner saves stay in `Saved/TestLayouts.json`.
- Music of the match (T557): the five pieces of WBC2, from `game-files/wbc2/Music/`, brought in by
  `unreal/scripts/ue/import_music.py`; when they play is in `content/mechanics/match-music.json`.
- `content/effects/`: special effects (T280): `library.json` is the Hub page `/game/effects`
  (films in `~/Projects/warlords-media/effects/`) and says who uses each one, `settings.json` is read by the game.
  Effects of a unit are made or linked in its Flow, "VFX" (T531): art slots `vfx/concept` and `vfx/attack`.
  How to make or redo one: `art/pipeline/vfx.md` (T536), followed by the chats that "Redo this effect" opens.
- `hub/`: web app (Node, port 5173) to browse design content, the WBC2
  reference and leave feedback. Runs as systemd user service
  `warlords-hub`. See `hub/README.md`.
- `agents/`: workflow (`README.md`) and work profiles (`profiles/`).
- `tasks/`: task files, the contract between implementer and reviewer.
- `.claude/agents/`: Claude subagents (`game-critic`; `art-reviewer` approves art in a "Do everything" run of the Hub, T650).
- `content/`: Warlords design content (races, units, worlds, models,
  feedback), all files. `content/balance/units/`, `content/mechanics/` and
  `content/attributes/` are the balance source of truth: edited in the Hub
  (T099), validated by `node hub/server/schema/cli.js`, read by the
  Unreal game. Agents follow `content/AGENTS.md` when editing them.

## Tools

- Ghidra 12.2 (`/opt/ghidra`), REA 7.0.0 as MCP server `rea` (config in
  `~/.config/rea/rea.json`, uses JDK 27).
- Scripted reference sessions: `reverse-engineering/scripts/play_wbc2.py` uses headless gamescope and a dedicated Wine prefix. See `reverse-engineering/README.md`.
- Node 26 (Hub), Python 3 + Pillow (scripts), ImageMagick, poppler.
- Playwright (Hub e2e, `npm run test:e2e` in `hub/`); browsers in
  `~/.cache/ms-playwright`. `npx playwright install` hangs on this machine;
  see `hub/README.md` for the manual install.
- The primary checkout is `/home/asantos/Projects/warlords` on `pc-gamer`.
  Its `origin` is `git@github.com:AlexandreSkal/warlords_remake.git`,
  and `main` tracks `origin/main`. The Windows clone can also use GitHub
  as its origin. Use one worktree per task. Push task branches for review.
- Critics (read-only subagents) in `.claude/agents/`: `game-critic`
  (general) and per-area `critic-architecture`, `critic-gameplay`,
  `critic-ui`, `critic-data`, `critic-security`.
- Blender 5.3 runs headless by script (`blender -b`). Blender MCP server
  `blender` in `.mcp.json` for a GUI Blender the owner opens; start steps
  and allowed tools in `art/pipeline/README.md`, "Blender MCP".
- Codex CLI also installed on this machine (`~/.local/bin/codex`), authenticated
  and verified (T009).

## Rules

- Before heavy work on this PC (Blender, Unreal, builds, bakes, anything of 2 GB or more), its estimated memory must be free
  (owner, 2026-12-29): start it with `agents/with-ram.py <job or GB> -- <command>`. With room it runs; without, it waits 20
  minutes, ends with 75, and you try again 20 minutes later. The Unreal scripts do it by themselves. "Memory of the PC" in `agents/README.md`.
- Always test every building, unit recruitment and upgrade through both a
  screen button click and its keyboard shortcut, in the tests of the Unreal
  screen (`Game/Hud/WarScreenTest.cpp`). Verify the resulting structure, unit
  or level. Extend both paths for every new action.

- Only units inside `content/art/unit-standard.json` enter the game (owner,
  2026-12-23). `import_light_unit.py` refuses the others.
- Every unit has at least two ways to move, and one fits its balance speed
  (owner, 2026-12-23): `movement` in `content/art/unit-standard.json`. The Hub
  warns and has a "Check animations" button on `/production/unit-standard`;
  tell the owner when a clip does not fit and propose one that does (T189).
- Every unit follows the art flow, ten art steps in order (owner, 2026-12-23):
  steps and limits in `content/art/unit-standard.json`, how-to in
  `art/pipeline/README.md` section 0. Before art work on a unit run
  `node hub/server/art-cli.js step <race> <unit>`; mark each step when done. After importing or changing a unit in
  Unreal, run `art/pipeline/tools/ue_unit_audit.py` and commit
  `content/art/unreal-units.json`; the Hub warns about units out of it.

- Make once what characters share (owner, 2026-12-29): before a concept, a Tripo run or a rig, look at the `REUSE` lines of
  `art-cli.js step` and at `content/art/shared-parts.json`; add what you find to that file ("Shared parts" in `art/pipeline/README.md`).

- Do not read or move `.env` or other secret files. Never store passwords or
  tokens in the repository or in files.
- WBC2 is the working reference (owner, 2026-12-09): its names, art,
  models, sounds and text may be used in content and the Hub until
  Warlords has its own. Do not add checks that block them.
- Similarity to WBC2 is not a reason to refuse or block a task (owner,
  2026-12-16). Warlords is an original game in development, not a copy to
  release. Game mechanics (converting mines within a radius, garrisons, Shift
  queues, heroes, tech trees) are common to many games and free to implement
  in our own code. WBC2 values are the development baseline; the owner will
  change them into Warlords' own rules, names and art before any release.
- Extracted game data, sprites and the game copy stay out of git.
