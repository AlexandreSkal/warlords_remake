# Hub structure proposal: organised by game entity (T012)

Author: `rts-rpg-expert` (Claude). Revision 2. It includes critic-ui and
critic-gameplay round 1 (see the last section). Status: ready for owner
review. Wireframe: `agents/proposals/hub-structure-wireframe.html`.

This review covers the state on 2026-12-08: `main` at `dbe980a`, the branch
`codex/T002-reference-dedupe`, tasks T002, T005, T008 and T011, and the
live Hub (`/api/content`, `/api/feedback`, `/api/reference/*`).

## 1. Summary

The Hub is organised by kind of file. Design JSON, worlds, `.glb` models
and extracted tables each sit in their own section. A designer works from a
game object (a race, a unit, a building level, a spell) and expects one page
with everything about it. This proposal reorganises the Hub around those
objects:

- **Game**: Design (vision, decisions), Races (units, buildings, tech tree,
  race hero), Heroes (professions, classes, abilities, skills, items), Magic
  (schools, spells), World (worlds, maps, campaign, neutrals), and Systems
  (economy, combat, progression), including balance views.
- **Studio**: Production (tasks, feedback, playtests, assets), the Design
  guide (the knowledge base) and the Reference library (WBC2).

`content/` moves to one folder per entity, with its binaries next to its
JSON. Balance rules become structured data computed by tested pure
functions, so the Hub can show counter and power views. A single migration
task moves the files and rewrites feedback targets, so existing comments
stay valid.

## 2. Review of the current Hub

### 2.1 Misplaced

| What | Where today | Problem |
|---|---|---|
| 3D models | Separate area `/models/<race>/<unit>` (`render()` in `hub/public/app.js`). Files are in `content/models/` and linked by `unit.model`. | A model belongs to one unit or one building level. The split adds a page jump and a second path to keep in sync. `art-animation-pipeline.md` calls for one asset per entity, each with validation. |
| Damage formula | The `damageCalculation` text on every unit (six copies of "Formula and inputs are pending."). | It is a global rule (`units-combat.md`, reference `combat.json`). A unit should hold only its inputs. |
| Worlds | Labelled "Level Design" (`/levels`). `maps` is a list of strings. | "Level design" is a discipline, not an object. Maps and the campaign are separate layers (`maps-world-campaign.md`). |
| Race → world link | `races/<race>.json` field `worlds` | This duplicates what the campaign and the maps already say. |
| `/design` landing | It renders the same cards as `/design/races`. | Duplicate route with no content of its own. |
| Comment on 404 | `missing()` → `heading(..., 'content/')` | Comments on a broken URL land on the root. |

### 2.2 Duplicated

- One unit has two pages: the design page and the model page. Both comment
  on `unit.path`, and both have a field-`model` target.
- The reference has "Game unit records" and "Manual unit tables". T002
  merges them.
- Building levels (`BKP0`..`BKP4`) look like duplicate records. T002 adds
  `level`, and this proposal models levels the same way.

### 2.3 Missing

- **The RPG half of the game.** Warlords has no data for buildings, levels,
  tech tree, heroes, professions, abilities, skills, items, schools, spells,
  maps, campaign, neutral units or objects, or systems. WBC2 has a table
  for most of these.
- **Balance views.** No view shows counters, cost efficiency, power per
  tier, or hero against army. The knowledge base names these as the core
  balance tools (`units-combat.md`, `balancing-data-telemetry.md`,
  `heroes-progression.md` open question 7).
- **Decisions and playtests.** There is nowhere to record owner decisions,
  playtest notes or balance changes. The knowledge pages end in open
  questions, but nothing shows which of them have been decided.
- **Two extracted datasets** are not shown: `tech-tree.json` and
  `combat.json` (`PROGRESS.md`, next step 3).
- **A feedback inbox**, asset status, search, and links from entities to
  the knowledge pages.
- **Stable reference targets.** Reference comments use `#<row index>`, and
  T002's dedupe shifts row indices. The live Hub has 0 comments today
  (`GET /api/feedback` → `[]`), so nothing is broken yet.

### 2.4 WBC2 boundary issue in the seed content

The whole seed roster in `content/units/humans/` copies the WBC2 Human set:
peasant, knight, griffon, black-mage, red-mage, white-mage
(`units-merged.json`, race `Humans`). Taken together, those six names
identify the source. This conflicts with the `AGENTS.md` rule. Owner
decision Q4.

### 2.5 Planned tasks that change the Hub

| Task | Change | Effect here |
|---|---|---|
| T002 | Reference dedupe, building `level`, disambiguating labels | Gives buildings their levels and makes stable keys possible |
| T011 | Task board `/tasks` | Becomes Production → Tasks. The URL stays as an alias. |
| T005 | Knowledge section `/knowledge`, Markdown rendering | Becomes the Design guide, linked from each entity page |
| T008 | Playwright | The safety net for the restructure. It must merge first. |

All four edit `hub/public/app.js`, so the restructure starts after they
merge.

## 3. Site map

```
Header: [Menu (phone)] Warlords Hub · Search (from T0m; absent before) · [N pending] · [Update]

GAME
/                                    Home: what needs the owner, gaps, drafts; temporary "What moved" card
/design/vision                       Pillars, core loop, target match length (decided values)
/design/decisions[/<id>]             Decision log; open questions marked open/decided
/races                               Races index: roster matrix, cost/power curve per tier
/races/<race>                        Race: identity, economy, roster, buildings, race hero, counter coverage
/races/<race>/units/<unit>           Unit
/races/<race>/buildings/<bld>        Building with levels
/races/<race>/tech-tree              Tech tree (computed)
/races/<race>/hero                   Race hero: the hero as a unit (stats, model, race abilities)
/heroes                              Hero rules, professions, classes
/heroes/professions/<p>              Profession: its classes
/heroes/classes/<class>              Class: stats per level vs army value, abilities, schools
/heroes/abilities/<a>  /heroes/skills/<s>  /heroes/items/<i>
/magic   /magic/<school>   /magic/<school>/spells/<spell>
/world                               Worlds, campaign, neutrals
/world/<world>   /world/<world>/maps/<map>
/world/campaign                      Regions, missions, rewards
/world/neutral[/units|objects/<id>]  Neutral creatures, mines, shrines, camps
/systems   /systems/<economy|combat|progression>   (balance views inside)

STUDIO
/production → /production/tasks
/production/tasks[/<id>]             T011 board (alias /tasks)
/production/feedback                 Feedback inbox (also a top-level Studio item)
/production/playtests[/<id>]         Playtest notes
/production/assets                   Asset library (computed)
/guide[/<id>]                        Knowledge base (T005, alias /knowledge)
/reference[/<dataset>[/<key>]]       WBC2 library on stable keys
```

`campaign` and `neutral` are reserved and cannot be world ids. The
validator rejects them (F11).

### Why this shape

- **Races are the main axis.** A faction's identity is its roster,
  buildings, tech gating and economy (`factions-asymmetry.md`,
  `buildings-tech-tree.md`). Units, buildings and the race hero nest under
  the race.
- **Heroes and Magic sit beside Races.** In WBC-style design, professions,
  classes and schools cut across races (`heroes-progression.md`,
  `magic.md`). The hero as a unit (base stats, model) belongs to the race
  (`races/<race>/hero`). The class adds the progression on top. Race pages
  list the classes and schools allowed (Q1).
- **Derived views, single sources.** The tech tree, tiers, "Appears in",
  balance matrices and the asset library are all computed. Stable IDs and
  one loader (`tools-editor-modding.md`) keep them from drifting.
- **Rules are data, not prose.** Combat, XP and spell power live as
  structured parameters with pure, tested model functions. The views use
  the same functions the game can port later. This follows
  `balancing-data-telemetry.md`: every number in data, and simulation on
  every data change.
- **World holds both layers and the neutrals.** Mines and neutral camps
  drive expansion in the core loop (`core-loop.md`,
  `economy-resources.md`).
- **Design records live in Game, research in Studio.** Vision and decisions
  are the game's own design. The knowledge pages are research, and their
  open questions link to decisions.

## 4. Where every current item goes

| Current item | New place | Reason |
|---|---|---|
| `/` cards | `/` dashboard + "What moved" card (for a few weeks) | The cards duplicate the nav |
| `/design` | `/design/vision` (the old landing redirects there) | The design area gets real content |
| `/design/races[/<r>[/<u>]]` | `/races[/<r>[/units/<u>]]` | Same entities |
| Race "Description" / "Units" (target `units`) | Race "Identity" / "Roster" (target `units` kept) | Same fields |
| Race "Worlds" (`race.worlds`) | Race "Appears in" (derived), in the main column | Removes a duplicated link |
| Unit Description, Role, Stats | Unit page, same names | Unchanged |
| Unit "Damage calculation" | Inputs on the unit. The rule goes to `/systems/combat`. Non-default text → `notes` | Global rule |
| Unit "3D model" link | Model panel right after the title | The point of T012 |
| Unit "Compare with WBC2" | Reference panel, saved pairing | Persistent |
| `/levels`, `/levels/<w>` | `/world`, `/world/<w>` | Named after the object |
| World "Maps" strings | Map pages | Maps get their own data |
| "All worlds", "All model races" links | Breadcrumbs | Same function |
| `/models`, `/models/<r>` | Dropped. `/production/assets?race=<r>` | Models belong to entities |
| `/models/<r>/<u>` | `/races/<r>/units/<u>#model` | Merged |
| `content/models/` + `unit.model` | Binaries in the entity folder | One place to rename |
| `/reference` cards, table filter/sort, record detail | `/reference`, unchanged in behaviour, on stable keys | Kept as the raw library |
| Reference datasets (units, buildings, spells, hero-classes, hero-races, hero-abilities, hero-skills, items) | Library + Reference panel on the matching entity | Comparison where the work happens |
| Reference `manual` | Removed by T002 if every row is matched | |
| `tech-tree.json`, `combat.json` (not shown) | Tech tree page and `/systems/combat` panels, + library | Fills the gap |
| `/reference/<ds>/<index>` URLs | Redirect to `/<key>`, or the page "This record moved" | Stable keys |
| Header "N pending" | Same; links to `/production/feedback` from T0d | Inbox |
| Header "Update" + `#notice` toast | Same button, states from `/api/update/status`, messages in `aria-live` | F2 |
| Feedback dialog | Same component everywhere | |
| `/tasks` (T011), `/knowledge` (T005) | `/production/tasks`, `/guide` (aliases kept) | Studio |
| Comment button on the 404 page | Dropped | |

## 5. Pages

### 5.0 Rules for every page

- **Layout.** Breadcrumb (`<nav aria-label="Breadcrumb">`, every segment a
  real route or a parent anchor), then the title with a Draft badge and
  Comment, then the **Model panel when the entity has one**, then the main
  column, then the side column. The side column order is the same
  everywhere: Comments, Reference, Design notes, Changes.
- **States (F3).** Each panel loads and fails on its own: skeleton while
  loading, an inline error with Retry, and the rest of the page keeps
  working. Special cases:
  - WebGL unavailable → static thumbnail plus a message.
  - A pairing whose WBC2 key no longer exists → "Paired record not found
    after re-extraction".
  - `HUB_REFERENCE_DIR` missing → the panel says so.
  - A broken cross-link (`producedBy` unknown) → shown in red with text,
    and also reported by the validator.
  - Comments whose target is gone → listed in the inbox as "orphaned".
- **Empty states (F4).** An empty section says what is missing, the content
  path, the schema, the task that adds it, and links to the matching WBC2
  dataset. Nav items show a count, or "empty".
- **Status is never colour alone (F9).** Status always comes with text or
  an icon ("No model", "missing: death", "differs"). Text contrast is at
  least 4.5:1 in both themes.
- **Keyboard and focus (F14, F15).** A skip link. Focus moves to the `h1`
  after navigation. `aria-current` is set on the page and its parent nav
  item. Tabs that change the URL are links, and level selectors are a
  `tablist` with arrow keys. `#model` focuses the panel once it renders.
  Comment buttons read "Comment (n)", with the accessible name
  "Comment on <entity> <field>".
- **Phone (F5), breakpoint 700 px as in the current CSS.** A "Menu" button
  with `aria-expanded` replaces the side nav. Wide tables scroll inside
  their box with the first column fixed. Building levels use a level
  selector, and the tech tree becomes a list by tier.
- **Changes tab.** For each entity file, a list of commits with dates and
  messages, from `git log --follow` on that file. This is the balance
  changelog (gameplay 2).

### 5.1 Home `/`
- Shows: tasks needing the owner, pending comments, open decisions, draft
  counts, entities missing a model or a required clip, and validator
  errors.
- Data: `/api/tasks`, `/api/feedback`, `/api/content`, `/api/validate`.

### 5.2 Design `/design/vision`, `/design/decisions`
- Vision: pillars, core loop and target match length, as decided values.
  Each links to its knowledge page (`vision-pillars.md`, `core-loop.md`).
- Decisions: one record per decision (`content/design/decisions/<id>.md`,
  with front matter `title, status: open|decided, date, knowledge:
  [page#question], affects: [paths]`). Knowledge pages show each open
  question with an "open" or "decided" badge, linked to its decision. The
  balance target bands (for example hero share of army value) live here
  and feed the views.

### 5.3 Races index `/races`
- Shows a **roster matrix** (tiers × races, with thumbnails and model
  status in text) and a **cost/power curve**: total cost on the x axis,
  power on the y axis (effective DPS × hits from the combat model), one
  series per race, points grouped by tier. Outliers are listed below as
  text.
- Data: units + `systems/combat.json` via `combat-model.js`.

### 5.4 Race `/races/<race>`
- Shows: Identity, Economy, Roster by tier (derived tier), Buildings, Race
  hero card, "Appears in", and **Counter coverage**: for each enemy damage
  type and tag, the best answer in this roster, with a warning when there
  is none (`factions-asymmetry.md`, `units-combat.md`). Side column:
  Reference (race and hero race), Design notes.
- `content/races/<race>/race.json`: `name, draft, placeholder?,
  description, playstyle, resources: {primary, secondary[]}, heroClasses,
  schools, buildingSet?` (Q13). `worlds` is removed.

### 5.5 Unit `/races/<race>/units/<unit>`
- **Model panel** (F7): a large viewer loaded only when visible, an
  "Expand" button (fullscreen dialog; Esc closes it and focus returns),
  preset view buttons (front, side, 3/4, top) and keyboard orbit, clip
  list as expected against found, and tri count. Static `thumbnail.png`
  everywhere else, so there is never more than one WebGL context per page.
- Main column: Description, Role, Stats, Tags, Bonuses, Cost, Production
  (`producedBy`, `requires`, derived tier), Abilities, Upgrades,
  Veterancy, Notes, a computed **"Effective against"** (top 3 targets and
  worst 3 matchups from the combat model), and "Appears in".
- `content/races/<race>/units/<unit>/`:
  - `unit.json`: `name, draft, placeholder?, description, role, tags[],
    producedBy: "<bld>@<level>", requires: ["<bld>@<level>" |
    "research:<id>" | "hero@<level>"], cost: {<resource>: n}, buildTime,
    popCost?, stats: {hits, speed, view, combatSkill?, armor: {<damage
    type>: n}, damage: {min, max, type}, range}, bonuses: [{vsTag,
    multiplier}], veterancy?, abilities[], notes?, model: "model.glb" |
    null, rig?, animations[]`
  - plus `model.glb`, `thumbnail.png`, optional `icon.png`.
- **Schema rules (gameplay 4, 8).**
  - The keys of `armor`, `damage.type` and `cost` come from
    `systems/combat.json` and `systems/economy.json`, not from a fixed
    list.
  - The validator warns when a cost uses more than one secondary resource.
  - `tier` is never stored. It is derived from `requires`.
  - Research ids are unique per race.

### 5.6 Building `/races/<race>/buildings/<bld>`
- Shows: a level selector (tablist). For each level: cost, build time,
  hits, armor, requires, units unlocked, research, model, and
  `animations` (idle, working, damaged, destroyed; F8). Also footprint,
  Reference (WBC2 levels by code), and Design notes
  (`buildings-tech-tree.md`).
- `building.json`: `name, draft, description, kind, footprint, levels:
  [{level, cost, buildTime, hits, armor, requires, research: [{id, name,
  cost, effect}], model, animations}]`, plus `level-N.glb`. Comments can
  target `levels.N.<field>`.

### 5.7 Tech tree `/races/<race>/tech-tree`
- A graph by tier on desktop and a list by tier on phones. Nodes are
  building levels, research, units and hero-level gates. Unresolved
  requirements are shown with text. Reference panel: WBC2 `tech-tree.json`.

### 5.8 Heroes
- `/heroes`: rules (level cap, stats meaning, death rule) from
  `systems/progression.json`, plus professions → classes.
- **Race hero** `/races/<race>/hero` (`races/<race>/hero.json` + model):
  base stats, race abilities, model, animations (F8, gameplay 6).
- **Class** `/heroes/classes/<class>`:
  - stat caps and growth per level;
  - abilities by level;
  - allowed races and schools;
  - a **Hero vs army table**: for each level 1..cap, hero power from
    `progression-model.js` and `combat-model.js` beside the army value of
    the same tier, with the target band from a decision record and a
    "within" or "outside band" status in text;
  - Reference panel.
- Profession, ability, skill and item pages: effect per level, cost, owner,
  source (drop, reward or craft), and a multiplayer flag for items.
- `content/heroes/{professions/<p>.json, classes/<c>/class.json,
  abilities/<a>.json, skills/<s>.json, items/<i>/item.json}`.

### 5.9 Magic
- `/magic`: rules (mana, cooldown, mastery levels, counter-magic) from
  `systems/magic.json`.
- School pages list mastery levels and spells.
- Spell pages show cost, target, effect per mastery as structured fields
  (`power`, `scaling`) computed by `spell-model.js`, a VFX asset slot and
  a Reference panel.
- `content/magic/<school>/{school.json, spells/<spell>/spell.json}`.

### 5.10 World
- World page: setting, biome, maps.
- Map page: preview, size, player slots, starts, the list of placed
  neutral objects and units, races present, and mode.
- Campaign: regions (world, map, owner race, reward), mission order.
- Neutral (gameplay 5): creatures and objects (mine with `income: {resource,
  rate}`, shrine, camp), each with stats or effect, and a model.
- `content/world/<world>/{world.json, maps/<map>/{map.json,
  preview.png}}`, `content/world/campaign.json`,
  `content/neutral/{units,objects}/<id>/<id>.json`.

### 5.11 Systems
- **Combat.** Structured parameters in `systems/combat.json`:
  `damageTypes, armorModel, armorCurve, minDamage, hitChance, tagBonuses`.
  The page shows them as fields, plus an **effective damage matrix**
  (attacker × defender, DPS per cost), with a filter by race and tier. The
  WBC2 `combat.json` panel sits alongside.
- **Economy.** Resources, roles, mine rules and income per minute.
- **Progression.** XP curve parameters and a chart.
- Each page embeds the summary and open questions of its knowledge page.
- **Pure functions with unit tests:** `hub/server/models/combat-model.js`,
  `progression-model.js`, `spell-model.js`. The game engine can port them
  later and the tests come with them.
- Not created yet, each deferred to its decision: `population`, `ai`
  (personality per race), `match` (victory, target length, modes) and
  `vision` (fog of war). See Q12.

### 5.12 Production
- **Tasks:** T011, unchanged.
- **Feedback inbox (F13):** one row per comment with entity, field, status,
  date and a target link. Rows in the next Update batch are marked, and
  orphans are flagged. Filters and empty state. The inbox is read-only:
  status changes come from Update or from the files.
- **Update status (F2):** `GET /api/update/status` returns idle or running,
  the `retryAfter` time on cooldown, the last run's result, the number of
  deferred comments, and the log file name. Both Update buttons read it,
  and messages go to `aria-live`. Log contents are not served; only the
  file name is shown.
- **Playtests:** `content/playtests/<date>-<slug>.md`, with front matter
  `build, races, result, decisions: []`.
- **Asset library:** every binary under `content/` (owner entity, type,
  size, tri count and clips for glTF, validation status), computed by
  scanning.

### 5.13 Guide and Reference
- Guide: T005, unchanged. A `sections: []` front matter field gives the
  "Design notes" links on entity pages.
- Reference library: the raw tables (after T002) plus the nested
  `tech-tree` and `combat` datasets. Record URLs use stable keys. When an
  old link cannot be mapped, the page "This record moved" links to a
  search.

## 6. WBC2 reference

- **A panel beside each entity** compares the paired record(s) field by
  field. The difference shows as a neutral Δ with the note "WBC2 balance is
  not a target" (gameplay 13). With no pairing, a picker filtered to the
  matching dataset is shown. Nothing in the panel pre-fills a Warlords
  field. The panel is labelled "External reference, do not copy names or
  art".
- **The pairing lives outside `content/`**, in
  `reverse-engineering/comparisons.json` (`{"<content path>":
  ["<dataset>:<key>"]}`).
- **Stable keys**, never only digits: units and buildings use `code`,
  spells `school/id`, classes and hero races a name slug, abilities
  `owner/name`, skills `skill`, items `item-<id>`.
- **URL redirects and comment-target rewrites are separate (F12).**
  - URLs `/reference/<ds>/<n>` redirect with 307 until the structure is
    stable, then 308. When `<n>` cannot be mapped safely after T002, the
    "This record moved" page is shown instead.
  - Comment targets `...json#<n>` are rewritten once by the T0c script,
    using the extraction the comment was made against. Comments that
    cannot be resolved keep their index plus `target.unresolved: true`.
- **WBC2 name check (gameplay 12).** The T0b validator compares every
  string in `content/` against the extracted names and codes, with
  `hub/server/schema/wbc2-allowlist.json` (versioned, for words the owner
  accepts as generic).
  - It runs in `npm run validate-content`, in tests (with fixtures), and
    after each Update run.
  - The rule is added to the Update agent's prompt.
  - Without extracted data (for example on Windows), the check is skipped
    with a warning.

## 7. Migration plan (Codex tasks)

The order is T002 → T011 → T005 → T008, then the tasks below. Every task
follows `tdd`, runs `npm test` and `npm run test:e2e`, and gets critic-ui
plus the critics listed.

E2E rules for every task (F19):
- locators by role and label, with named landmarks;
- no waits on CSS classes or timers;
- a 360×640 viewport check that `scrollWidth <= clientWidth` on each new
  page.

| ID | Goal | Scope | Deps | Tests first |
|---|---|---|---|---|
| T0a | Split `app.js` into a router + page modules + shared components: panel with its own states, breadcrumb, comment button with labels, focus handling, skip link. Stub pages with empty states for every new route, so later tasks touch only their own module. | `hub/public/**`, `hub/test/**`, `hub/e2e/**` | T005, T008 | Router: every old and new route → a page id. Current e2e green. A failing panel API leaves the rest of the page rendered. |
| T0b | Schema v2 + validator (`npm run validate-content`, `GET /api/validate`):<br>- keys from the systems files; tags, bonuses, `popCost`, `veterancy`, `combatSkill`;<br>- tier derived; `hero@level` and `research:` requirements;<br>- reserved ids; secondary-resource warning;<br>- cross-references; WBC2 name check with allowlist;<br>- stable reference key function.<br>Critics: data, gameplay. | `hub/server/schema/**`, `hub/server/reference-keys.js`, `hub/package.json`, `hub/test/**` | T002, T005 | Valid fixture passes. Each of these fails with a path: broken reference, unknown armor key, stored `tier`, reserved id, a WBC2 name not in the allowlist. Keys stay stable when rows are reordered; digit-only keys are rejected. |
| T0c | **Atomic layout switch.**<br>- Migration script (`git mv`, `--dry-run`, safe to run twice): rewrites feedback targets and adds `target.legacy`; drops `damageCalculation` (non-default text → `notes`) and `race.worlds` (written to the report).<br>- Switches the loader and `validTarget` (nested dotted fields, array indices).<br>- **Adapts the old pages so the current e2e stays green (F6).**<br>- Update hook: edit scopes limited to `*.json` under the new folders, WBC2 rule added to the prompt, validator run after each Update with the result in the log.<br>- README "Design content".<br>Critics: data, security. | `content/races/**`, `content/units/**`, `content/worlds/**`, `content/world/**`, `content/models/**`, `content/feedback/**`, `hub/scripts/**`, `hub/server/files.js`, `hub/server/index.js`, `hub/server/update-hook.js`, `hub/public/pages/**` (adaptation only), `hub/test/**`, `hub/README.md` | T0a, T0b | One fixture comment per old target kind passes `validTarget` after migration, keeping id, status and timestamps. A second run changes nothing. The hook's allowed tools match the new scopes and allow no `.glb` edits. Existing e2e green. |
| T0d | Shell, Home, Race, Unit and the inbox:<br>- nav groups with counts and a phone Menu;<br>- Home with "What moved";<br>- Race and Unit pages;<br>- Model panel (lazy, Expand, view presets, keyboard, clip check, WebGL fallback);<br>- feedback inbox (moved here, F20);<br>- 307 redirects for all old URLs. | `hub/public/pages/{home,race,unit,feedback}.js`, `hub/public/components/{nav,model-panel}.js`, `hub/public/{index.html,style.css,viewer.js}`, `hub/server/index.js` (routes), `hub/e2e/**` | T0c | Each old URL redirects. A fixture `.glb` shows and a missing clip is named in text. Expand opens, Esc closes, focus returns. Without WebGL the thumbnail shows. A comment on `stats.armor.fire` is created. Menu toggles `aria-expanded`. The inbox lists the fixture comment and an orphan. |
| T0e | Building page (level tablist, animations per level) + tech tree (graph, phone list, hero-level and research nodes). | `hub/public/pages/{building,tech-tree}.js`, `hub/server/tech-tree.js`, `hub/test/**`, `hub/e2e/**` | T0d | Tree builder from fixtures, including unresolved requirements and derived tier. Arrow keys change level. A comment on `levels.1.cost.gold`. |
| T0f | Heroes (rules, professions, classes, race hero, abilities, skills, items) + Magic (rules, schools, spells). Race hero has the Model panel. | `hub/public/pages/{heroes,profession,hero-class,race-hero,ability,skill,item,magic,school,spell}.js`, `hub/e2e/**` | T0d | E2E per page type. Empty states name the path and task. |
| T0g | World, maps, campaign, neutral units and objects. | `hub/public/pages/{world,map,campaign,neutral}.js`, `hub/e2e/**` | T0d | A map lists its neutral objects, campaign region links work, a reserved id is rejected (via T0b). |
| T0h | Systems pages + **model functions** `combat-model.js`, `progression-model.js`, `spell-model.js` + knowledge `sections` links. Claude adds `sections` to `content/knowledge/*.md` in its own commit. Critics: gameplay. | `hub/server/models/**`, `hub/public/pages/{systems,system}.js`, `hub/public/components/design-notes.js`, `hub/server/files.js` (knowledge field), `hub/test/**`, `hub/e2e/**` | T0d | Combat model: fixed fixtures (armor curve, min damage, tag bonus ×3, hit chance) give the expected numbers. XP curve: known points. Each system page renders its fields. |
| T0i | **Balance views** (new, gameplay 1 and 6):<br>- effective damage matrix (DPS per cost) on `/systems/combat`;<br>- cost/power curve on `/races`;<br>- counter coverage on race pages;<br>- "Effective against" on unit pages;<br>- hero vs army table with target bands from decisions;<br>- text status for each.<br>Critics: gameplay. | `hub/public/components/{matrix,power-curve,counter-coverage,hero-vs-army}.js`, `hub/server/models/balance.js`, `hub/test/**`, `hub/e2e/**` | T0f, T0h, T0l | `balance.js` on fixtures: matrix values, a race with no answer to a tag gets flagged, hero power outside the band is flagged. The phone view of the matrix scrolls inside its box. |
| T0j | Reference panel + `comparisons.json` + pairing UI + library on stable keys + "This record moved" + `tech-tree`/`combat` rendering + neutral Δ. Critics: data. | `hub/public/components/reference-panel.js`, `hub/public/pages/reference*.js`, `hub/server/comparisons.js`, `hub/server/index.js` (routes), `reverse-engineering/comparisons.json`, `hub/test/**`, `hub/e2e/**` | T0d, T002 | Pairing writes never touch `content/`. An orphaned pairing shows its message. URL `/reference/units/<n>` redirects or shows "moved". A pairing survives reload. |
| T0k | Production: tasks moved under `/production/tasks`, `/api/update/status` and Update states (409, 429 with Retry-After, timeout, deferred), playtests, asset library. Critics: security. | `hub/public/pages/{tasks,playtests,assets}.js`, `hub/server/{assets,update-status}.js`, `hub/server/index.js` (routes), `hub/server/update-hook.js` (status export only), `hub/test/**`, `hub/e2e/**` | T0d, T011 | Status for each state with the fake launcher. The asset scan finds fixture binaries with their owner and clips. `/production` redirects to tasks. Log contents are never served. |
| T0l | Design records: vision, decisions, open-question badges on knowledge pages, and the Changes tab (`git log --follow` run with fixed arguments and a validated path). Critics: security, gameplay. | `hub/public/pages/{vision,decisions}.js`, `hub/public/components/changes.js`, `hub/server/{decisions,history}.js`, `hub/server/index.js` (routes), `hub/test/**`, `hub/e2e/**` | T0h | A decision links to its knowledge question and the badge turns "decided". The history of a fixture repo lists commits. A path outside `content/` is rejected. |
| T0m | Search (F1): a client index of entities, reference rows, guide pages and tasks; results grouped by type; ARIA combobox; `/` shortcut; "No results". Until this task merges, the header has no search field. | `hub/public/components/search.js`, `hub/server/search-index.js`, `hub/server/index.js` (route), `hub/test/**`, `hub/e2e/**` | T0d, T0j | Index from fixtures. Keyboard-only flow: `/` → type → arrows → Enter opens the page. No results message. |

Notes:
- **Shared files.** `hub/server/index.js` (routes) is shared by T0d, T0j,
  T0k, T0l and T0m, so they run in sequence or rebase in turn. T0e, T0f
  and T0g can run in parallel after T0d.
- **Content seeding is separate design work** (critic-gameplay): the
  systems files first, then the vertical-slice race. It depends on Q4.
- **Docs.** T0c updates `hub/README.md`. After T0d, the coordinator updates
  `AGENTS.md` "Structure".

## 8. Open questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Are hero classes and spell schools tied to races, or shared? | Shared sections. Each race lists what it allows, and the race hero holds the race-specific part. Works with either answer. |
| Q2 | Buildings: one file with levels, or one file per level? | One `building.json` with `levels[]`, plus a model per level. |
| Q3 | Store the WBC2 pairings inside `content/` or outside? | Outside: `reverse-engineering/comparisons.json`. |
| Q4 | The whole seed roster (peasant, knight, griffon, black/red/white mage) copies the WBC2 Human set. What should happen to it? | Before T0c, either rename every unit with Warlords names, or keep them as `placeholder: true` with neutral names (for example `worker`, `cavalry-1`, `flyer-1`, `caster-1..3`). Recommended: placeholders now, real names when the race is designed. Add no names to the WBC2 allowlist for this roster. |
| Q5 | Keep the raw WBC2 tables? | Yes, under Studio. |
| Q6 | What is a "world"? | A setting with maps. The campaign has regions. `race.worlds` is dropped and "Appears in" is derived. |
| Q7 | `/levels` → `/world`? | Yes. Old URLs redirect. |
| Q8 | Where does the knowledge base go? | It stays as the Design guide, linked from entities. Its open questions link to decision records. |
| Q9 | What does the asset library cover? | Every binary under `content/`, computed. |
| Q10 | Where do shared rigs live? | `content/shared/rigs/<body-type>/`, created with the first rigged unit. |
| Q11 | Git LFS for binaries? | Plain Git until the GitHub remote exists, then LFS for `content/**/*.glb`, `*.png`. |
| Q12 | Which future system pages: population, AI, match rules, fog of war? | Add each only once its decision record exists. No stubs until then. |
| Q13 | Can races share one building set with per-race overrides (gameplay 7)? | Decide with the race count (`factions-asymmetry.md`). If yes: `content/building-sets/<set>/` plus `race.buildingSet` and per-race override files. Schema v2 keeps the optional `buildingSet` field so the decision does not require a migration. |

### 8.1 Owner answers (2026-12-09)

The owner approved the structure. Q1, Q2, Q3, Q5, Q7-Q12 follow the
recommendation. Changes from the recommendation:

- **Q4 - WBC2 unit names for now.** Units keep the WBC2 names during the
  prototype, as a design reference. Every such record has
  `placeholder: true`. The T0b validator allows WBC2 names only on
  placeholder records, fails on any other record, and lists the
  placeholders still to rename. Art, models, sounds and text from WBC2
  stay out of `content/`. Names are replaced once the game skeleton is
  ready, before any public build.
- **Q6 - World is a conquest map.** One world map divided into regions.
  Each race starts in its home region and fights to take other regions.
  Each region gives a benefit to its owner. Current victory rule: control
  every region. Data: `content/world/world.json` (`regions: [{id, name,
  homeRace, adjacent: [ids], benefit: {kind, value}, map}]`,
  `victory: {rule: "control-all"}`), and a battle map per region under
  `content/world/maps/<map>/`. The campaign page from 5.10 becomes the
  World map page (regions, adjacency, home regions, benefits).
- **Q13 - Mostly per-race buildings, a few shared.** Follow the WBC2
  layout for now: each race has its own buildings, and a few (for example
  the mines) are shared. Shared buildings live in
  `content/buildings/shared/<bld>/building.json`; a race lists the shared
  ones it uses in `race.sharedBuildings`. Revisit after the skeleton.

Tasks: T0a-T0m became T015-T027 (see `tasks/`).

## Critic review (round 1)

critic-ui: approve with changes. critic-gameplay: approve with changes
(its last line said "request changes"; the four changes it required are
gameplay 1–4, all accepted).

| Finding | Response |
|---|---|
| UI F1 search | Accepted. New task T0m. No search field until it merges. |
| UI F2 Update states | Accepted. `/api/update/status` and button states in T0k. Only the log file name is shown; logs are not served (no new security surface). |
| UI F3 states | Accepted. §5.0 States; panels fail on their own (T0a); e2e in T0d, T0j and T0k. |
| UI F4 empty sections | Accepted. Empty states name the path, schema, task and WBC2 dataset; nav counts. |
| UI F5 phone | Accepted. Menu button, Model after the title, tables scroll inside their box, level tablist, tech tree as a list. The 360×640 `scrollWidth` check is in every task. |
| UI F6 T0c/T0d gap | Accepted. T0c adapts the old pages and keeps the current e2e green. |
| UI F7 viewer | Accepted. Lazy viewer, Expand dialog, view presets, keyboard, static thumbnails, one WebGL context per page. |
| UI F8 hero/building models | Accepted. Race hero page with Model panel; `animations` per building level. Requirement 2 is now met without divergence. |
| UI F9 colour only | Accepted. Text labels on every status; 4.5:1 contrast; wireframe fixed. |
| UI F10 breadcrumbs | Accepted. Segments are routes or parent anchors; `nav aria-label="Breadcrumb"`. |
| UI F11 `campaign` id | Accepted. Reserved ids (`campaign`, `neutral`) rejected by T0b. |
| UI F12 index vs URL | Accepted. URL redirects and target rewrites are separate; keys are never only digits; "This record moved" page; 307 then 308. |
| UI F13 inbox | Accepted. Columns, next-batch mark, orphans; read-only; top-level item in Studio. |
| UI F14 keyboard | Accepted (§5.0). |
| UI F15 comment labels | Accepted (§5.0). |
| UI F16 side order | Accepted. One order; "Appears in" in the main column. |
| UI F17 `/production` | Accepted. Redirects to tasks. |
| UI F18 mapping gaps | Accepted. Rows added to §4. |
| UI F19 locators | Accepted (§7 e2e rules). |
| UI F20 pending pill | Accepted. The inbox moved into T0d. |
| UI F21–23 | Accepted: breakpoint 700 px; "What moved" card. Theme: the wireframe follows the system setting only; the Hub's theme is out of scope. |
| Gameplay 1 balance views | Accepted. New task T0i (matrix, cost/power curve, counter coverage, "Effective against"). |
| Gameplay 2 decisions, playtests, changes | Accepted. `/design/decisions`, `/production/playtests`, Changes tab (T0l, T0k). |
| Gameplay 3 structured formulas | Accepted. Structured `combat.json`; pure model functions with tests in T0h. |
| Gameplay 4 schema keys and fields | Accepted. Keys come from the systems files; `tags`, `bonuses`, `combatSkill`, `popCost`, `veterancy`; secondary-resource warning (T0b). |
| Gameplay 5 neutrals | Accepted. `content/neutral/`, `/world/neutral`, maps list objects, mine `income` (T0g). |
| Gameplay 6 hero vs army, professions, abilities | Accepted. Hero vs army table (T0i), professions, abilities, race hero (T0f). |
| Gameplay 7 building sets | Accepted as owner question Q13; `buildingSet` reserved in schema v2. |
| Gameplay 8 tier, research, hero level | Accepted. Tier derived, research ids unique per race, `hero@level` requirement. |
| Gameplay 9 vision | Accepted. `/design/vision` in Game. |
| Gameplay 10 AI, match, vision systems | Accepted as explicitly deferred (Q12). |
| Gameplay 11 seed roster | Accepted. The expert's "acceptable" view is withdrawn; Q4 is an owner decision on the whole roster. |
| Gameplay 12 name check | Accepted. Moved to the T0b validator with an allowlist; runs after each Update; rule added to the Update prompt (T0c). |
| Gameplay 13 Δ framing | Accepted. Neutral Δ with "WBC2 balance is not a target". |
| Gameplay 14 wireframe screens | Accepted. Races index and Hero class screens added. |

Nothing was rejected. Two partial choices:
- **F2:** I chose "show the log file name only" over a log route, to avoid
  new security surface.
- **F21:** making the Hub theme switchable is out of T012's scope.
