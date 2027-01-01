# Warlords Hub

Use Node.js 26 on the Linux host. From the repository root:

```sh
cd hub
npm install
npm start
```

Open http://localhost:5173 on the host or http://HOST_LAN_IP:5173 from another machine on the same network. The default bind address is `0.0.0.0:5173`. This app accepts feedback without signing in, so run it on a trusted network. Set `HUB_HOST=127.0.0.1` for host-only access.

```sh
HUB_HOST=0.0.0.0 HUB_PORT=8080 HUB_REFERENCE_DIR=/path/to/extracted npm start
npm test
```

Dependency installation requires registry access or a populated npm cache. Once installed, the app and model viewer work offline.

Every route checks the HTTP `Host` header to protect against DNS rebinding.
The Hub accepts `localhost`, `127.0.0.1`, the machine hostname, its
`<hostname>.local` name, and the machine's LAN IPv4 addresses, with an
optional port. Set
`HUB_ALLOWED_HOSTS=hub.example,studio.example` on the server to allow
additional hostnames. List names without ports in `HUB_ALLOWED_HOSTS`.
Missing or unlisted hosts receive HTTP 421.

## Browser tests

Run from `hub/` on Windows or Linux:

```sh
npm ci
npx playwright install chromium
npm run test:e2e
```

If Chromium extraction stalls on pc-gamer (CachyOS), inspect the cache
with `npx playwright install --list` and use the manual Linux x64 install
below. The revision (`V`) and Chrome for Testing version (`CFT`) come from
the Chromium entries in `node_modules/playwright-core/browsers.json`.
Check both values after updating Playwright.

```sh
(
  set -eu
  V=1208
  CFT=145.0.7632.6
  cache="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
  downloads=$(mktemp -d)
  trap 'rm -f "$downloads/chrome.zip" "$downloads/headless.zip"; rmdir "$downloads"' EXIT
  mkdir -p "$cache/chromium-$V" "$cache/chromium_headless_shell-$V"
  curl -fL -o "$downloads/chrome.zip" "https://cdn.playwright.dev/builds/cft/$CFT/linux64/chrome-linux64.zip"
  curl -fL -o "$downloads/headless.zip" "https://cdn.playwright.dev/builds/cft/$CFT/linux64/chrome-headless-shell-linux64.zip"
  unzip -oq "$downloads/chrome.zip" -d "$cache/chromium-$V"
  unzip -oq "$downloads/headless.zip" -d "$cache/chromium_headless_shell-$V"
  touch "$cache/chromium-$V/INSTALLATION_COMPLETE" "$cache/chromium_headless_shell-$V/INSTALLATION_COMPLETE"
)
npm run test:e2e
```

For a custom cache, set `PLAYWRIGHT_BROWSERS_PATH` to a writable absolute
directory and use the same value during installation and testing. The
default Windows cache is `%LOCALAPPDATA%\ms-playwright`.

The suite starts a loopback Hub on an OS-assigned port for each worker and
copies the Hub and committed fixtures into a temporary directory. Feedback
and Update logs are written there, and the fixture server uses a missing
executable path for Codex. The Update button test intercepts the request
in the browser. No game files or
generated reference data are needed. The Windows symlink case requires
permission to create file symlinks.

On failure, screenshots and traces land in `test-results/`. Open a trace
with `npx playwright show-trace test-results/<test>/trace.zip`.

## Reference of a race

`/races/<race>/reference` (T602) shows and edits `content/art/<race>/reference.json`: who the people are, the base prompt, its proofs and the
pictures. "Approve the prompt" stores the hash of the text, so any later change waits for the owner again. "Add a picture" takes PNG, JPEG or WebP up to
20 MB into `references/<race>/` of the art media folder, outside git. `server/race-reference.js` serves only pictures named in the file.

## Service

On the host the Hub runs as a systemd user service. The unit file is
`systemd/warlords-hub.service`, symlinked into `~/.config/systemd/user/`:

```sh
ln -sf "$PWD/systemd/warlords-hub.service" ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now warlords-hub
systemctl --user restart warlords-hub      # after server changes
journalctl --user -u warlords-hub -f       # logs
```

It starts with the owner's login session; `sudo loginctl enable-linger asantos`
makes it start at boot.

## Flow: start Claude from the Hub

`/production/flow` (first tab on a phone) shows what is running, what needs a
decision and what comes next for every unit with art, and starts any other unit
of any race. One button per stage: three concepts (Fiel, Nosso estilo, Moderna; T233), choose one, approve it and
make the views, 3D, rig, animation, add it to Unreal. "Not good?" sends a note and asks for new
versions; "Request new version" on a card does the same for one item. Pressing
a button that goes on approves what is waiting in the stage before it and marks
its art steps. The last stage, Unreal (T371), ends with "Approve it in the game", which starts no
chat: it shows once `model/assembled` has a file named `in-game*` or `in-match*`, and for a unit
when the Unreal audit has no warning. Approving on a card marks a step too, once the newest
version of everything it needs is approved.

Each press opens a Claude chat through Orca, which must be open on the PC. The
same chat is in Orca on the phone. One run per unit (and one for its effects), ten in total (owner,
2026-12-24). Ten chats that draw or write are fine; several that render in
Blender or Unreal at once fill the 32 GB of this PC.

**Do everything** (T650), on the art page and where a new unit starts, makes all that is left in one chat: stages, voice,
picture, upgrades, effects, Unreal. After each result another agent, `art-reviewer`, approves it in the place of the owner or
sends it back; the panel lists what it approved and why, and "Request new version" on a card still changes any of it. It goes on
from where the unit is, so pressing it again continues a run that stopped. It uses Tripo credits. Nothing else runs on that unit
meanwhile. Not for screens. Code: `server/auto-run.js`; rules: "Do everything" in `../agents/profiles/claude-manual.md`.

**Do the whole race** (T654), on `/races/<race>`, does that for every unit, hero, building and the panels of a race, with its
base prompt first, its tech tree beside them and a match with all of it at the end. The Hub opens the next chat by itself, one a
minute, while there is room; the page says what each one does and what it waits for. What another race made or shares is not made
twice, and a unit made from another waits for it. It goes on after a restart of the Hub; "Stop opening chats" ends it, and a new
press takes up what is left. State: `state/race-runs.json`. Code: `server/race-run.js` (the queue), `race-items.js` (what a race
is made of), `race-prompts.js`, `room.js` (memory and usage).

"Make the voice" (T267) stands beside the stages: the Hub makes the WBC2 lines of the unit
itself in a few seconds, without a chat, and one approval covers all of them. See
`art/pipeline/voice/README.md`.

**Picture** (T534) as well: what the cards of the game show, made from the 3D model by Blender in
about 3 seconds, without a chat. The owner sees it on black beside the WBC2 one, turns it (side,
height, pose, moment) and approves; only then the Hub writes `content/ui/pictures/<id>.png` and its
line in `pictures.json`, which the next match shows. "Request new version" on `picture/card` starts
Claude, for what the sliders cannot do. Code: `server/pictures.js`, `server/card-picture.js`; the
same from the command line: `node hub/server/picture-cli.js <race> <unit> --turn 300`.

**VFX** (T531) stands there too, for every unit and building, in two stages. "Create a new effect"
has pictures of it made (`vfx/concept`); once the owner approves them, a run makes it in Unreal.
"Use this effect" links one of the library (those with a `units` list) without a concept. Both
end with `vfx/attack`, the effect up close, and a new `model/assembled` with the film of the unit;
"Approve the effect" approves both, or only the effect while the unit itself waits for its first
approval in the game. The Unreal part needs a unit that is in Unreal and runs alone on it; the
concept may go beside another run of the same unit. Code: `server/vfx.js`.

**Upgrades** (T553) stands there for a building that sells some: the pictures on the cards of its researches
and of its next level, painted again after WBC2. They are drawn along with the concept of a building, or by
"Draw the missing pictures"; they need no approval and are in the game at once. "Request new version" on one
draws it again. `/production/upgrades` shows those of a whole civilization, with the WBC2 one beside each, and what is
missing. Code: `server/upgrades.js`, `server/upgrade-publish.js`; from the command line
`node hub/server/upgrade-cli.js list <race>`. The list needs `extracted/upgrades.json` ("Rebuild" in
`reverse-engineering/README.md`). How they are drawn: "The pictures of the upgrades" in `art/pipeline/README.md`.
The tech tree of a race and the page of a building show them too, with our picture of every level in each style beside
the WBC2 ones (T624): `server/building-evolution.js`, `public/components/building-evolution.js`.

On the owner's PC the service sets `HUB_PAIRING=off` (owner, 2026-12-23): any
device on the home network may press the buttons, with no code. Whoever can open
the Hub there can have Claude run commands on the PC, so do not forward this
port or `warlords.alex` to the internet.

Without that setting a device is paired once: `node hub/server/pair.js` on the
PC gives a code that works once, for 10 minutes, to type in the Hub. Only a hash
is kept, in `state/devices.json` (gitignored). The pairing belongs to the
browser and the address used.

| Variable | Default | Use |
|---|---|---|
| `HUB_PAIRING` | on | `off`: the home network needs no code |
| `HUB_VOICE_PYTHON` | `~/.local/opt/warlords/voice/.venv/bin/python` | Python of the voice step |
| `HUB_BLENDER` | `blender` | Blender of the pictures |
| `HUB_MAX_RUNS` | 10 | Runs open at the same time |
| `HUB_RACE_RUNS` | 8 | Chats of a whole race at the same time |
| `HUB_RACE_USAGE` | 85 | Percent of the Claude usage above which a race opens no chat |
| `HUB_STATE_DIR` | `state/` | Paired devices and list of runs |
| `ORCA_BIN` | `~/.orca/cli/bin/orca` | Orca command |

Code: `server/art-flow.js` (stages and prompts), `server/runs.js`,
`server/devices.js`. Tests use `e2e/fake-orca.cjs` and never start Claude.

## Matches

`/production/matches` reads what the game wrote down of each match (T279), from
`warlords-media/matches` (`HUB_MATCHES_DIR`): results, charts, units, and findings
by the fixed rules of `public/match-analysis.js`. The same for an agent:

```sh
node hub/server/match-cli.js                 # batches and the last matches
node hub/server/match-cli.js <id> --events   # one match, everything
```

When the owner asks what was wrong in his match: take the newest one of kind
`player`, look at his marks (F8) and their pictures first, then the findings, then
the events around them. A finding is a hint; look in the code before calling it a bug.

## Phone first

Styles start from the phone: one short header, main places in a bar at the
bottom, targets of at least 44 px, fields of 16 px (iOS zooms below that) and no
sideways scroll at 360 px. `e2e/mobile.spec.js` checks this; add new pages to it.
The Hub can be added to the home screen and opens on Flow.

## Design content

Add UTF-8 JSON files under `../content/`. Use lowercase letters, digits,
and hyphens for entity IDs. Edits appear on the next page load.

| Location | Fields |
| --- | --- |
| `races/<race>/race.json` | `name`, `description`, `draft`, optional `sharedBuildings` with shared building IDs |
| `races/<race>/units/<unit>/unit.json` | `name`, `description`, `role`, `stats`, optional `notes`, `model` (local filename or null), `draft` |
| `races/<race>/buildings/<building>/building.json` | Race building with a `levels` array |
| `buildings/shared/<building>/building.json` | Shared building with a `levels` array |
| `world/world.json` | `name`, `description`, `regions` (home race, adjacency, benefit, and map for each region), `victory.rule` set to `control-all` |
| `world/maps/<id>/map.json` | a map of the game (T715): `level` in Unreal, `about`, `size` in metres, `starts`, `mines`, `grounds`, `pictures` beside it. One for each map of `test-layouts.json`; `/world` shows them with the open tasks that have `map` in `area` |
| `world/etheria.json` | the provinces of the campaign map (T628), page `/world/provinces`: owner, race that defends it, `land` and `sea` neighbours (both ways), bonus, tribute, `stage` (goal, idea); checked by `server/schema/campaign.js` |
| `world/maps/<map>/map.json` | Named battle map for a region |

Export standard glTF 2.0 from Blender without optional geometry or texture
compression. Place `model.glb` or `model.gltf` next to `unit.json` and set
`model` to that filename. Keep accompanying buffers and textures in the
entity folder and use relative URIs. The viewer uses local Three.js
modules and requires WebGL 2.

Run `npm run validate-content` or GET `/api/validate` to check the
layout and cross-references. Update appends the same validation report to
the run log. Feedback on nested fields uses paths such as
`stats.armor.fire` and `levels.0.hits`.

To migrate a legacy content root, run
`node scripts/migrate-content.js --dry-run` from `hub/` to preview the
moves. Run it again without `--dry-run` to apply them. Use `--content <dir>`
to select another content root. The report includes the removed race-to-world
assignments. Use `--reference <dir>` only with the historical extraction
that the indexed reference comments were created against. Comments without
a unique stable reference key retain their index and are marked unresolved.
Changed targets keep their original path and field in `target.legacy`.

## Editing balance, mechanics and attributes

The Hub edits three content folders, one JSON file per item, each with
`format` and `version` (rules for agents: `../content/AGENTS.md`):

| Folder | Format | Version |
|---|---|---|
| `balance/units/<id>.json` | `warlords-balance-unit` | 1 |
| `mechanics/<id>.json` | `warlords-mechanic` | 1 |
| `attributes/<id>.json` | `warlords-attribute` | 1 |

The formats live in `public/editable.js`, shared by the server, the browser
form and the CLI. Unknown fields and versions are rejected. Mechanics carry
`status`: `proposed`, `accepted`, `implemented` or `verified`. Check one
file with `node server/schema/cli.js <file>` (paths relative to the current
directory); `npm run validate-content` checks these folders too.

- `GET /api/content-files?folder=<folder>` lists a folder's files.
- `GET /api/content-file?path=<path>` returns `path`, `sha256`, `document`
  and validation `errors`.
- `POST /api/content-file` takes `{ path, sha256, document }`. `sha256` is
  the value read, or `null` to create a new file. The server answers 409
  when the file changed since it was read, checks again right before the
  atomic rename, and copies the previous file into `backups/` (gitignored;
  `HUB_BACKUP_DIR` overrides it). The newest 1,000 copies are kept
  (`HUB_BACKUP_LIMIT`). Invalid documents get 400 with `errors`;
  bodies over 256 KiB get 413. Only the three folders are writable, and
  symbolic links in them are refused.

Rules on balance sheets and attribute links are checked against the
mechanic catalog: an unknown mechanic id or an undeclared rule parameter
fails the save, the CLI and the folder report.
`GET /api/balance` returns `{ units, mechanics, attributes }`, each entry
`{ path, sha256, document, errors }`.

- **Balance** (`/balance?race=<race>`): one sortable table of every sheet,
  filtered by race. Changing a cell saves that file with its sha256; a 409
  keeps the value and offers to reload the unit.
- **Unit pages** (`/races/<race>/units/<unit>`) show the matching sheet
  (same race or listed in `races`, same id or WBC2 code) with links to
  attributes and mechanics, and add or remove rules. A new rule gets the
  mechanic's parameter defaults.
- `/mechanics/<id>` shows parameters, tables, linked attributes and the
  units that use it; `/attributes/<id>` what it affects and its mechanics.
  Both open from the values of a card on the Mechanics map; the old lists
  (`/mechanics`, `/attributes`, `/systems`) lead there (T261). Guide articles
  declare `sections: [/mechanics/<id>]` (old `/systems/` paths still match).

The 144 sheets are seeded from WBC2 by
`reverse-engineering/scripts/seed_balance.py`.

Every page links to `/edit/<folder>/<id>`, a generic form that checks a draft while typing and
keeps it when a save fails. Edits stay uncommitted. **Pending changes**
(`/production/changes`, `GET /api/pending-changes`) lists the files under
`content/` that differ from the last commit, with a diff. Comments in
`content/feedback/` are left to the Feedback inbox.

## Mechanics map

`/game/mechanics`, **Mechanics map** in the menu (T251), is a canvas of every game
mechanic from `../content/mechanics-map/` (one file per segment, format in its README):
what WBC2 does, what Warlords does and how far Unreal is. The files are read on each load.

- A card has its decision (colour, sign and word) and its state in Unreal (empty, half or
  full circle). Zoomed out it keeps the signs and enlarges the name.
- The boxes on top count done, partial and none in Unreal and the open questions of a
  segment; pressing one goes to it. The chips count, explain the colours and filter.
- A chosen card shows two boxes: **WBC2 reference** (how it works there) and **Warlords
  (new)** (whether our game has it, whether Unreal does, and our rule when it differs).
  It lights its links; a link counts from both ends. The address keeps card and filters:
  `?at=economy/dry-mine&decision=open,changed&state=none&first&q=mine`; `?in=attributes` opens on a segment.
- Drag, wheel, two fingers; Tab enters the cards, arrow keys walk them, Escape closes.
- A broken file or mechanic is named above the canvas and the rest still shows.
- `GET /api/mechanics-map` returns `{ segments, missing, problems }`. The checks are in
  `server/schema/mechanics-map.js`, the layout in `public/mechanics-map.js` (no DOM), and
  `public/components/canvas.js` is the drag and zoom, shared with the Genealogy.

## Effects

`/game/effects`, **Effects** in the menu (T280), shows the special effects of the game: what
to decide, our films and what the reference games do. All of it is
`../content/effects/library.json`, read on each load. A clip `blood` is `blood.mp4` in
`effects/` of the media folder and `blood.jpg` in `../content/effects/stills/`, both served
at `/effects-media/`. A question with `decided` moves from "To decide" to "Decided".
"Redo this effect" (or "Make this effect" for an idea) opens a Claude chat about that effect, one at a time, with the
owner's note and the method of `../art/pipeline/vfx.md` (T536); `redoEffect` of `POST /api/runs`.
Comments point at `effects.<id>` or `questions.<id>` of that file. `units` of an effect lists the art
(`dwarves/aadr`) that uses it and lets other units take it (T531); without the list it belongs to no unit.

## Art pipeline

`/production/unit-standard`, **Art flow** in the menu (T153, T155), shows the
ten art steps every unit follows and what each unit in Unreal misses (`content/art/unit-standard.json` against
`unreal-units.json`); Home and the art pages repeat the warning.
"Check animations" on it compares the clips that move each unit with the speed the match
gives its present balance speed: `content/mechanics/move-speed.json` (T189, T324; `movement` in the standard).

The UI page (`/game/ui`) lists the screens of the game (T538): art of kind `screen` in `content/art/ui/`, with the four
steps of `content/art/screen-standard.json` and one picture for each state in a version. Their page is the one of units,
plus "All options": every option side by side, "Start again from" another and "Draw another option" at any time. The
lists of units leave them out; the Flow page has them. The orders are `screenGoals` in `server/art-flow.js`.
"Panel backgrounds" on the same page has one set for each civilization (T551): art of kind `screen` in
`content/art/<race>/hud-panels/`, with a start button for those that have none; the orders are `panelGoals`.

Art marked as a building (`art-cli.js set <race> <id> --kind building`, T173) follows
the eight steps of `content/art/building-standard.json` and has no Rig section. A slot can
have a title (`art-cli.js title`): named options read "A · Barro e Ferro" in the Version
lists, the comparisons and the genealogy. Art compare also takes our own buildings.
The page of a building has the Art pipeline panel (T229): "Create three concepts" makes the
art as a building, without the WBC2 level in its name, and starts the first run. The Flow then has the same
buttons as for a unit. The four mines (`BRG`, `BRS`, `BRM`, `BRC`) and the quest buildings (`BMSH`, `BZMA`, T234; `BZPY`, T253)
are in Common beside the temples (T231),
with the three guardians (`BWGC`, `BWGS`, `BWGI`, T237) and what spells summon (`BWIC`, `BWBR`, `BMBP`, `BMCP`, T240); the Spider Eggs (`BMEG`) are in Dark Elves. The orders of each stage are `buildingGoals` in `server/art-flow.js`.

Buildings with levels (T372): the Keeps, the Eyrie, the Summoning Tower, the Lightning Spire and the
mines have a Level switch on their art page (`?level=2` in the address). Each level has its own flow,
summary and sections; the slots of a level above the first start with it (`concept/level-2`,
`model/level-2-light`). `levels` in `building-standard.json` says which buildings, how many levels and
their steps: `upgrade` (the level below raised, with an upgrade animation) or `size` (mines, which never
change level: a ruin and a return for each). A run takes the levels chosen in "Levels in this run",
all that stand at the same stage unless changed. An upgraded level never gets ahead of the one below,
and a new concept of level 1 sends the levels back to theirs. Each level ends with its own
"Approve it in the game" (`model/level-2-assembled`). Their steps are not marked: files and approvals say it. Code: `public/building-levels.js`, `levelFlows` and `levelGoals` in `server/art-flow.js`.

Building styles (T369): a base can have several styles, listed in `buildingStyles` of
`content/art/<race>/style.json`, the original first. A building's `art.json` says its `style`; the
same building in another style is art of its own (`citadel` and `citadel-wbc2`), so versions,
steps and approvals never mix. The Building style dropdown is on `/production/art`, the art page
of a building, `/races/<race>/buildings` and the page of a building; the browser remembers the
choice and `?style=<id>` sets it. A style without art for that building offers to start it.

Bodies of a hero (T598): `heroBodies` of `content/art/<race>/style.json` lists the bodies a player can choose, each art of its
own, and the portraits of each (option slots of `hero-portraits`). The art page of a body has the Hero body dropdown and shows
its portraits. Code: `server/hero-bodies.js`, `public/components/hero-bodies.js`.
`GET /api/art-styles` lists the styles of every race, `/api/art-styles/<race>/<id>` the ones of a
building with its art in each. `styleNotes` in `server/art-flow.js` tells a run the style.
The portraits are a set, not options of one design (T700): their Flow has one stage, shows each one that waits with its Approve
button, and is finished when all are approved.

`/production/art` lists every unit with art and its progress per stage
(concept, views, model, rig, animation), plus the art steps done and the next
one. `/production/art/<race>/<unit>`
shows one card per item (for example `concept/body`, `concept/helmet`,
`model/body`, `animation/walk`). A card shows one version, the latest whose
verdict is not `hard_fail`, and says which one is approved; the Version
dropdown reaches all the others (T147). It also has the verdict, Tripo or
Blender data, a compare dialog, uploads, approvals and requests, which act on the version
shown. Unit pages link to it from the Art pipeline panel.

- The menu keeps Art pipeline, Art flow and Art compare in one **Art** group (T167).
- Art compare (T167): `/production/art/compare` opens over the whole screen with
  one to four items of equal width. Each is chosen by race, units or buildings,
  name, what to show (WBC2 reference, 3D model, concept, views, in game,
  animation) and version. The address keeps it:
  `?item=<race>/<units|buildings>/<id>/<show>[/<slot>/<vNNN>/<file>]`, repeated;
  without a file the item follows the current lead version.
  `public/art-compare.js` picks what is offered, without DOM.
- Large 3D (T167): Open 3D view and Compare on a card use the same dialog
  (`public/components/art-screen.js`). Compare shows one thing on both sides,
  chosen in What to compare: 3D model, picture or in game. Pictures have a wipe,
  videos play and step together, models turn together. A closed or replaced
  model frees its WebGL context.
- The large WBC2 pictures come from `extracted/reference-sheets/`
  (`build_reference_sheets.py`), linked by game code in `/api/catalog` as
  `portrait` and `sheet` and served at `/reference-assets/sheets/`. Without them
  the small icon shows.
- Sections (T155): Concept, Views, Model, Rig, Animation and Art steps (T157) start closed and
  are built when opened; Go to the card in Full unit opens the right one. They
  stay as the owner left them until the page is left.
- Art steps (T155): the checklist at the end of the page
  (`GET`/`POST /api/art-steps/<race>/<unit>`, `server/art-steps.js`). Marks are
  in `steps` of `art.json`; a step needs the ones before it and the files in
  `needs`. A newly approved concept sends the later steps back to redo.
- Slot names decide the grouping: `<item>-t<N>` (gear tier) and
  `<item>-tripo` (Tripo take) join the card of `<item>`. Any other name, such
  as `attack-leap`, is an item with its own card.
- Concept (T150): `concept/character` and every `concept/option-<x>` are
  proposals for the same unit, so they share one card; it opens on the approved
  one, else the newest character, else the newest option. `concept/body` (the T-pose) is what the views are made
  from: it shows in the body card of Views, group T-pose.
- In game (T150): `in-game.png|jpg|mp4` in a version is a picture of its own,
  under the sheet or model. Only the concept and `model/assembled` have it and
  say "not made yet" without it. A video wins over a still.
- Text (T149): beside the picture only the version and state, one short line and
  open requests. The line is the first statement of the note, without task
  numbers (`public/art-text.js`). The Details button has the rest by subject;
  the prompt and raw tool data are folded. Do not put more text on a card.
- Genealogy (T148): `/production/art/<race>/<unit>/tree`, linked from the page
  and from each card (it replaced the History list). A canvas of version cards
  joined by what each was made from: drag, wheel or buttons to zoom, `?at=<slot>@<vNNN>`
  to open on one. A slot shows its latest version until it is opened. Choosing a
  card lights its lineage; approve, request and delete are in the side panel.
  `public/art-tree.js` builds the graph and layout, without DOM.
- `sources` on a version (optional, `["concept/axe@v001"]`) says what it was
  made from in other slots; `basedOn` is the earlier version in its own. The
  server refuses missing sources and loops, and a deleted version hands its
  origins to what was made from it. Uploads take `from=` (repeatable).
- Version codes (T194): `code` on a version (`VA02`) is the id people read; pages
  show it instead of `vNNN` when there is one. `server/version-codes.js` gives it
  on every write of a slot, `art-cli.js codes <race> <unit>` fills old manifests.
  Addresses, folders and the API keep `vNNN`. The rule is in
  `art/pipeline/README.md`, section 1.
- Views cards show every picture. Views and Model list each concept item, with
  "Not made yet." when it has nothing there. `concept/character` and
  `concept/option-<x>` show the whole unit, so they get no such place.

- Manifests: `content/art/<race>/<unit>/art.json` (`warlords-art` v1).
  Versions never overwrite older ones; approving moves a pointer.
- Images are stored next to the manifest, in git. Videos, GLB, FBX, blend
  and other files go to `HUB_ART_MEDIA_DIR` (default `../../warlords-media`
  from the content folder, that is `~/Projects/warlords-media/art/...`), outside git.
- Uploads are raw POST bodies limited by `HUB_ART_MAX_UPLOAD_MB` (default
  1024). `/art-media/...` serves the files with Range support.
- The 3D view decodes Tripo's meshopt GLBs; the page CSP allows
  `wasm-unsafe-eval` for that decoder.
- Agents use `node hub/server/art-cli.js` (see `content/AGENTS.md`).
- Linking (T131): `GET /api/art/<race>/<unit>?name=` also matches the
  manifest's `unitId` or the same name in the race, so catalog unit pages
  (`/races/dwarves/units/adix`) show art made as `dwarves/dwarf-infantry`.
  A second art with the same name in a race is refused (409 with `existing`).
- Delete: `DELETE /api/art/<race>/<unit>[/<stage>/<slot>[/<vNNN>]]`, with a
  confirmation in the page. Files move to `<media>/.trash/`.
- Full unit: the top of the unit art page is a summary: the WBC2 portrait of
  the matching catalog unit, the concept and the assembled 3D, each with its
  in-game picture. The cards with dropdown and buttons are in Concept and
  Model. Compare offers the WBC2 portrait as a side.

### Movements, before and after

`/production/art/<race>/<unit>/motion` (T727) plays two versions of a movement side by side in 3D, without Unreal: the approved one and
the newest, at the speed of the match, half or a quarter, from the camera of the game or any side. The address keeps clip and versions.
It needs the `<Clip>.glb` of each version. Give the time of the match with `--tool '{"provider":"blender","clip":{"seconds":1.1}}'`; a walk
also has `stride`, metres in one loop, and the floor goes by under it. Logic in `public/motion.js`, page in `public/pages/motion.js`.
Units under `sweeps` in `content/effects/settings.json` raise dust where their weapon scrapes the ground (`public/motion-dust.js`, drawn by
`public/dust-view.js`); the button "Dust" hides it.

## Shared parts

`/production/shared-parts` shows `content/art/shared-parts.json` (T645): each group with its base and state, who shares it and
what stays its own, the units several civilizations have, and the units with a model of their own. `server/shared-parts.js`
joins it with the balance and the art; `/api/shared-parts`. The steps of a unit carry `reuse`, shown on its art page, by
`art-cli.js step` and in the prompts of the Flow.

## Speed

The Hub is Node and plain browser modules, without a build step. What was heavy
was the art, so the server gives light copies (T174):

- `/art-media/...?w=480` or `960` is a WebP of a picture or the first frame of a
  video, `?w=light` a small GLB (1024 px textures, at most about 200,000
  triangles, meshopt). `server/previews.js` makes them with `sharp`, `ffmpeg` and
  gltf-transform (`server/model-preview.js`, a separate low-priority process) and
  keeps them in `hub/cache/` (`HUB_CACHE_DIR`), which can be deleted. New art is
  prepared in the background every 5 minutes (`HUB_PREVIEW_WARM=0` turns it off).
  Without the tools the original is sent.
- Pages use them through `pictureAttrs`, `videoAttrs` and `modelUrls` in
  `public/art-data.js`. Use these for new pictures. Tapping a picture opens the
  original; 3D has **Original quality**.
- `&v=<first 8 of the sha256>` lets the browser keep a file for good. Everything
  else has an ETag and answers 304; text goes out as brotli or gzip
  (`server/send.js`). A service worker would need HTTPS.
- Each page names its scripts up front (`server/module-preloads.js`).

## Reference data

The default reference directory is `../reverse-engineering/extracted/` relative to the Hub. Override it with `HUB_REFERENCE_DIR` (relative overrides resolve from the working directory). The Hub reads `units.json`, `units-merged.json`, `buildings.json`, and `spells.json` at runtime.

- `GET /api/reference/manual` returns unmatched rows and the total count
  before filtering. Each row keeps its zero-based `manual_index` from
  the full flattened manual. `GET /api/reference/manual/<manual_index>`
  returns that row and, when matched, the unit's name, code and position.
  The matched page links to the unit and sends feedback to
  `units-merged.json#<position>` with field `manual_by_race.<group>`.
  Unmatched pages send feedback to `units.json#<manual_index>`.
- `GET /api/reference/units` returns unit records with `races`, source
  `files`, and `manual_by_race`, a map from manual group to the matched
  row and its `manual_index`. The canonical source file supplies `raw`
  and the parsed stats. When several files share a code, the matching
  filename stem takes precedence, and `raw_by_file` maps alternate
  filenames to their hex data.
- The units, manual and buildings endpoints can return a `warning`
  string. Parse warnings start with `[units]` or `[buildings]`.
  Malformed merged unit data leaves the manual rows available. If
  multiple valid unit entries claim the same `manual_index`, the manual
  endpoint warns and uses the first match.
- A building that grows (Citadel 1 to 5, Eyrie 1 to 3) is one record in
  `/api/catalog`; each entry of `levels` has its own code, picture, cost and hits.
  `components/building-levels.js` shows them all on the building card, in the
  Flow and on the art page; Art compare picks one as the version (T243).
- Building records carry `level` and `show_level`. The latter controls
  whether the record name includes the level. Regenerate `buildings.json`
  to refresh the labels. The `raw` and `raw_by_file` fields are collapsed
  in record details and omitted from tables and comparisons.

### WBC2 user interface

`/reference/ui` (card **User interface** on `/reference`) shows the WBC2
screens with numbered region boxes, a table of the regions (position and
size on a 1024x768 screen) and the manual's hot keys. The regions are
hand-written in `../reverse-engineering/notes/wbc2-ui.json`; the images and
`hotkeys.json` come from `<reference>/ui/`, built by
`reverse-engineering/scripts/capture_ui.py collect` (see
`reverse-engineering/notes/wbc2-ui.md`). Missing images and hot keys show an
empty state.

- `GET /api/reference/ui` returns `{ observed, screen, screens, hotkeys, missing }`.
  Each screen carries `frame`, `regions`, and `image`, `fallback` and
  `sprites` URLs only for files that exist.
- `GET /reference-assets/ui/<name>.png` and
  `/reference-assets/ui/sprites/<name>.png` serve those images.

### AoE2 reference

`/reference/aoe2` (menu **Reference: AoE2**) is the Age of Empires II DE
reference beside WBC2: units (filter by class, age, civilisation), buildings,
technologies, civilisations, a detail page per record, and
`/reference/aoe2/ui`, the HUD with numbered regions and a side-by-side WBC2
comparison. Rows, icons and the HUD picture come from `<reference>/aoe2/`,
built by `reverse-engineering/scripts/extract_aoe2.py` (see
`reverse-engineering/README.md`); regions, the comparison and the list of
screenshots to capture are hand-written in
`../reverse-engineering/notes/aoe2-ui.json`. Missing data shows an empty state.

- `GET /api/reference/aoe2` returns `{ manifest, missing, sections }`.
- `GET /api/reference/aoe2/<units|buildings|techs|civs>` returns
  `{ rows, missing, manifest }`; `icon` is an asset URL or null.
- `GET /api/reference/aoe2/ui` returns `{ observed, screen, screens, compare,
  captures, wbc2, missing }`.
- `GET /reference-assets/aoe2/ui/<name>.png` and
  `/reference-assets/aoe2/icons/<units|buildings|techs|civs>/<name>.png`
  serve the images.

### Reference pairings

The Hub stores pairings in `../reverse-engineering/comparisons.json`.
Each key is a path relative to `content/`, and its value is an array of
`<dataset>:<key>` strings. The Hub sorts the paths and arrays on write.

- `GET /api/comparisons?path=<content-path>` returns the pairing array for
  an existing entity.
- `GET /api/comparisons?orphaned` returns `{ pairs, missingDatasets }` for
  the **Orphaned pairings** section on `/reference`. Each row is
  `{ path, pair }`. Pairings for existing content are skipped when their
  reference dataset is missing, and the section warns about that dataset.
- `POST /api/comparisons` accepts JSON with `path` and exactly one of
  `add` or `remove`. The response is the updated array. An added key must
  identify a unique record in the dataset allowed for the entity. A saved
  pairing can be removed after its content file disappears. Repeating a
  removal succeeds and returns the current array.

| Dataset | Stable key |
|---|---|
| `units`, `buildings` | Record code, preserving case |
| `spells` | School slug followed by `/` and the numeric spell ID |
| `hero-classes` | Class name slug |
| `hero-races` | Race name slug |
| `hero-abilities` | Owner slug followed by `/` and the ability name slug |
| `hero-skills` | Skill name slug |
| `items` | `item-<id>` |

Slugs use lowercase letters and digits separated by hyphens, with accents
removed. Digit-only keys are invalid.

## Game structure

Open **Game structure** at `/knowledge`. The index groups pages by area
and sorts each group by numeric order. Each page shows its draft status
when applicable, a table of contents, and comment buttons for the whole
page and its headings.

Add UTF-8 files under `../content/knowledge/`. Use lowercase letters,
digits, and single hyphens in the filename. The filename without `.md`
is the page ID. Start the file with this front matter:

```yaml
---
title: Economy and resources
area: Systems
order: 1
status: draft
---
```

Use `draft` or `reviewed` for the status. The bundled renderer supports
headings, paragraphs, flat lists, emphasis, code, and links. Raw HTML is
shown as text. Link destinations are limited to HTTP(S), root-relative
paths, and fragments.

Use `GET /api/knowledge` for the index and `GET /api/knowledge/<id>` for
page metadata, rendered HTML, and heading IDs. Feedback targets use
`knowledge/<id>.md` with a null field for the page or the generated heading
ID for a section. Knowledge comments are available for manual review.
`HUB_CONTENT_DIR` can point the server at an isolated content directory
for testing, including where it reads and writes feedback.

## Tasks

Open **Tasks** in the navigation to browse the read-only board. It shows
owner actions, work in progress, and open tasks above the collapsed Closed
group. The browser remembers whether Closed was expanded. Open an ID to
see its fields and the body rendered with the same Markdown renderer.

The board reads `../tasks/T<digits>-<slug>.md` directly from disk. Update
status in those files. The front matter supports one field per line,
inline lists for fields such as `depends_on`, and comments starting with
`#` outside quoted values. Use `waiting_on: owner` with `owner_action`
to surface work for the owner.

The read-only JSON endpoints are `GET /api/tasks` and
`GET /api/tasks/<id>`. Set `HUB_TASKS_DIR` to use another task directory,
such as a fixture directory when running tests.

## Feedback and Update

Comments are JSON files named `content/feedback/<id>.json`. Each holds one comment:

```json
{
  "id": "eaca627e-5f71-4508-ba0e-f9b4d7d0ea14",
  "target": { "path": "units/humans/peasant.json", "field": "stats.hits" },
  "text": "Consider a lower starting value.",
  "suggestion": "",
  "status": "pending",
  "createdAt": "2026-12-08T12:00:00.000Z",
  "updatedAt": "2026-12-08T12:00:00.000Z"
}
```

Design item paths are relative to `content/`. A null field targets the whole page or item. The `units` field on a race targets its roster, which is assembled from the unit files. Collection targets use logical paths such as `content/races/`. Reference targets use the logical path `reverse-engineering/extracted/<file>.json`, regardless of configuration, with `#<zero-based row index>` for an individual record. Manual unit indices use the flattened table order. Row indices identify the current file order and can shift when an extraction is regenerated. Reference feedback is stored alongside design feedback.

Update selects up to 20 of the oldest pending comments, saves their IDs and
an ISO 8601 timestamp in `content/feedback/update-request.json`, then starts
one `codex exec` process in the content folder. The response includes the log
filename and the number of pending comments deferred to a later run. With
no pending comments, Update reports that there is nothing to process.

An Update during a run returns HTTP 409. Pending work during the cooldown
after a run returns HTTP 429 with a retry timestamp and a `Retry-After`
header in seconds. Set `HUB_UPDATE_COOLDOWN_MS` in the Hub service environment
to override the five-minute cooldown, or set it to zero to disable it.

Set `CODEX_BIN` to override the default executable, `codex`. The systemd
service sets it to `~/.local/bin/codex`, which is outside its PATH. The process
receives only `PATH`, `HOME`, `LANG`, `USER`, and any `XDG_*` variables. It
receives the snapshot and comments through standard input, with the comments
labeled as untrusted JSON. Codex is instructed to process only the snapshot
IDs, edit only the targeted design JSON, and set each handled comment to
`done` using the snapshot timestamp as `updatedAt`. Reference and collection
comments stay pending for manual review.

Codex runs without the user's configuration, hooks, rules, apps or plugins.
Its sandbox shows commands only `content/`, the Codex installation and basic
system files. They can write only to `races/`, `world/`, `buildings/shared/`,
`balance/`, `mechanics/`, `attributes/` and `feedback/`, and have no network.
The prompt includes `content/AGENTS.md`. After the run the Hub validates the
content; a comment marked done whose balance, mechanics or attributes file
fails validation is set back to `pending` and noted in the run log. Web search is disabled. A unit test runs
real commands in this sandbox when Codex is installed, without using tokens.

If Codex has reached its usage limit the run fails, the comments stay pending
and nothing else is started. Press Update again once the limit resets.

Codex has no turn limit, so the timeout bounds each run. Set `HUB_UPDATE_TIMEOUT_MS` to override the
ten-minute timeout. On timeout, the Hub logs the event and sends SIGTERM,
then sends SIGKILL one second later if the process has yet to close. The
next run can start after the process closes and the cooldown expires.

Each run writes stdout and stderr to a gitignored
`hub/logs/update-<timestamp>-<run-id>.log` file. Changes are left uncommitted
for the owner to review.

To add a page, register its route in `public/routes.js` and create
`public/pages/<id>.js` with a default renderer that accepts named parameters.
The server builds its module list at startup. Restart the service after adding
a module.

### Hub theme

The theme samples RGB colours from the extracted WBC2 interface in
`reverse-engineering/extracted/xcr/GlobalPict/`. Each value below is an
unmodified colour from the indicated bitmap.

| Token | RGB | Source |
|---|---|---|
| `--backdrop` | `#080808` | `MMBackground.bmp`, menu backdrop |
| `--surface` | `#171b2b` | `EditBar.bmp`, editor bar |
| `--border` | `#ab601f` | `GraveyardFrame.bmp`, bronze frame |
| `--text` | `#f2f2f2` | `NewFont_MediumWhite.bmp`, glyph |
| `--muted` | `#c4c4c4` | `NewFont_MediumLight.bmp`, glyph |
| `--accent` | `#ffc03e` | `GraveyardFrame.bmp`, gold highlight |
| `--button-text` | `#1a0e09` | `MMBackground.bmp`, dark brown |

The title and section headings use system Georgia. The navigation icons
are original, decorative SVGs served from `/icons/`.
