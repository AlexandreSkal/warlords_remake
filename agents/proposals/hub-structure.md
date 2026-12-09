# Hub structure proposal: organised by game entity (T012)

Author: `rts-rpg-expert` (Claude). Status: draft for critic-ui,
critic-gameplay and owner review. Wireframe:
`agents/proposals/hub-structure-wireframe.html`.

State reviewed on 2026-12-08: `main` at `dbe980a`, branch
`codex/T002-reference-dedupe`, tasks T002, T005, T008, T011, and the live Hub
(`/api/content`, `/api/feedback`, `/api/reference/*`).

## 1. Summary

The Hub is organised by kind of file: "Game Design" holds JSON records,
"Level Design" holds worlds, "3D Models" holds `.glb` files, and
"Reference" holds extracted tables. A designer works the other way round,
starting from a game object (a race, a unit, a building level, a spell) and
expecting everything about it on one page: stats, cost, what produces it,
its model and animations, comments, and the reference comparison. This
proposal reorganises the Hub around those objects:

- **Game**: Races (units, buildings, tech tree), Heroes (classes, skills,
  items), Magic (schools, spells), World (worlds, maps, campaign), and
  Systems (economy, combat, progression).
- **Studio**: Production (tasks, feedback inbox, asset library), Design
  guide (knowledge base), and the Reference library (WBC2 raw tables).

`content/` moves to one folder per entity, with the entity's binaries next
to its JSON (`races/<race>/units/<unit>/{unit.json, model.glb}`). A
one-time script moves the files and rewrites every feedback target so
existing comments stay valid.

## 2. Review of the current Hub

### 2.1 Misplaced

| What | Where today | Problem |
|---|---|---|
| 3D models | Separate area `/models/<race>/<unit>` (`renderUnit` links out to it; the `models` branch of `render()` in `hub/public/app.js`). Files under `content/models/`, linked by `unit.model`. | A model belongs to one unit or one building level. Splitting it from the unit makes the reviewer jump between pages and lets the model path drift from the unit (two places to rename). The art pipeline page argues for one exportable asset per entity with validation metadata (`art-animation-pipeline.md`, "Blender conventions" and "Automation"). |
| Damage formula | `damageCalculation` text on every unit (`content/units/humans/*.json`, six copies of "Formula and inputs are pending."). | Combat resolution is a global rule (damage type against armor type; `units-combat.md`, and the reference `combat.json`). A unit should hold only its inputs (damage, type, armor). The formula belongs on the Combat system page. |
| Worlds | Labelled "Level Design" (`/levels`), with `maps` as a free array of strings. | "Level design" names a discipline, not an object. Maps and the campaign are separate objects with their own data (`maps-world-campaign.md`: strategic campaign layer plus tactical battle maps). |
| Race to world link | `races/<race>.json` field `worlds`. | The link runs the wrong way. A race appears in a world because the campaign puts it there. Keeping the link on the race duplicates campaign data. |
| "Game Design" landing page | `/design` and `/design/races` render the same race cards (`render()`, branch `area === 'design'`). | The landing page is an umbrella label with no content of its own, and it is a duplicate route. |
| Comment target on 404 | `missing()` calls `heading('Page not found', 'content/')`. | A comment made on a broken URL lands on the root collection. |

### 2.2 Duplicated

- **Two views of one unit**: the unit design page and the unit model page
  both comment on `unit.path`. The model page targets field `model`, and the
  design page has a "3D model" section with that same target.
- **Reference units**: "Game unit records" and "Manual unit tables". T002
  merges the manual rows into the unit records and hides the tab when every
  row is matched.
- **Buildings with the same name** (`BKP0`..`BKP4`) look like duplicates in
  the reference. T002 adds `level`, which confirms they are levels of one
  building. The proposal models them that way in Warlords too.

### 2.3 Missing

- **Warlords entities exist only as reference tables, if at all.** There
  are no Warlords buildings, building levels, tech tree, hero classes,
  skills, items, spell schools, spells, maps, campaign or systems data.
  Every one of these has a WBC2 table (`buildings`, `spells`,
  `hero-classes`, `hero-races`, `hero-abilities`, `hero-skills`, `items`)
  but no design counterpart, so the Hub cannot show the RPG half of the
  game.
- **Two extracted datasets are not shown**: `tech-tree.json` (buildings by
  race and tier) and `combat.json` (damage types, tables, rules). They are
  nested objects that the flat table view cannot render (`PROGRESS.md`,
  next step 3).
- **No feedback inbox**: the header shows only "N pending". You cannot list,
  filter or open the comments in one place.
- **No asset status**: nothing shows which units still have no model,
  missing animation clips, or a tri count over budget.
- **No links from content to the knowledge base**: T005 adds `/knowledge`
  as a separate library, but a unit page does not lead to
  `units-combat.md`, and the economy rules do not lead to
  `economy-resources.md`.
- **Fragile reference targets**: reference comments use
  `#<row index>` (`hub/README.md`, "Feedback and Update"). T002 removes
  duplicate rows, which shifts indices. The live Hub has 0 comments today
  (`GET /api/feedback` returns `[]`), so nothing is broken yet, but stable
  keys are needed before reference comments pile up.

### 2.4 Content rule issue found during the review (not a Hub bug)

The seed roster `content/units/humans/` uses WBC2 Human unit names
verbatim: `black-mage`, `red-mage`, `white-mage`, and also `knight` and
`peasant`. Check: `units-merged.json`, race `Humans`. This conflicts with
the rule in `AGENTS.md` that WBC2 names never enter Warlords content. The
three mage names are distinctive. Knight and Peasant are common nouns. See
open question Q4.

### 2.5 Planned tasks that change the Hub

| Task | Change | Effect on this proposal |
|---|---|---|
| T002 | Reference dedupe, `level` on buildings, labels such as `Name (School)` | Gives buildings their levels. Stable keys (unit `code`, building `code`, spell `school`+`id`) become possible. |
| T011 | Task board at `/tasks` | Becomes Production → Tasks. The `/tasks` URL is kept. |
| T005 | Knowledge section at `/knowledge`, Markdown rendering | Becomes the Design guide (Studio). Pages are also linked from entity and system pages. |
| T008 | Playwright suite | Every migration task below adds or updates e2e tests. It must merge first so the restructure has a safety net. |

All four edit `hub/public/app.js`. Restructuring starts after they merge.

## 3. Proposed site map

```
Header: Warlords Hub · search · [N pending → /production/feedback] · [Update]

GAME
/                                   Home: status dashboard (what needs the owner, drafts, gaps)
/races                              Races index: roster matrix (race × tier)
/races/<race>                       Race: identity, economy, roster, buildings, hero traits
/races/<race>/units/<unit>          Unit: model + animations, stats, cost, production, compare, comments
/races/<race>/buildings/<bld>       Building: levels L0..Ln, unlocks, research, model per level
/races/<race>/tech-tree             Tech tree (computed from buildings + units)
/heroes                             Heroes: hero system rules, classes index
/heroes/classes/<class>             Hero class: stat caps, abilities, allowed races, spell access
/heroes/skills/<skill>              Hero skill: effect per level
/heroes/items/<item>                Item: slot, effect, source
/magic                              Magic: system rules (mana, mastery), schools
/magic/<school>                     School: mastery levels, spell list
/magic/<school>/spells/<spell>      Spell: cost, effect per mastery, VFX asset
/world                              World index: worlds + campaign entry
/world/<world>                      World: setting, biome, maps
/world/<world>/maps/<map>           Map: preview, size, players, resources, races present
/world/campaign                     Campaign: regions, missions, progression rewards
/systems                            Systems index
/systems/<system>                   economy | combat | progression | population (rules + data + guide)

STUDIO
/production                         Production overview (milestones later)
/production/tasks[/<id>]            Task board (T011), alias /tasks
/production/feedback                Feedback inbox (all comments, filters, Update)
/production/assets                  Asset library (every binary under content/, by owner entity)
/guide[/<id>]                       Design guide = knowledge base (T005), alias /knowledge
/reference[/<dataset>[/<key>]]      WBC2 reference library (raw tables, stable keys)
```

### Why this shape

- **Entity first, discipline second.** RTS content is defined per faction:
  roster, buildings, tech gating and economy rules make up a race's
  identity (`factions-asymmetry.md`, `buildings-tech-tree.md`). A designer
  balancing a race needs its whole roster and tree on one screen. Races are
  therefore the main axis, with units and buildings nested under them.
- **Heroes and Magic sit beside Races, not under them.** In the WBC-style
  model, hero classes and spell schools cut across races (WBC2 has 20
  classes for 12 hero races; schools are learned through skills;
  `heroes-progression.md`, `magic.md`). Nesting them under races would
  duplicate them or force an early design choice. Race pages still show
  which classes and schools they allow (open question Q1).
- **The tech tree is a view, not a file.** One source of truth: units
  declare `producedBy` and `requires`, and building levels declare
  `requires`. The tree page is computed from those fields. This follows the
  "stable IDs, one loader" practice (`tools-editor-modding.md`) and keeps
  gating data out of a second file that could drift.
- **World holds both layers.** The campaign (strategic layer) and maps
  (tactical layer) are separate objects with their own data
  (`maps-world-campaign.md`).
- **Systems pages hold the rules that every entity uses**: the damage-type
  and armor model, the resources and their roles, and the XP curve
  (`units-combat.md`, `economy-resources.md`, `heroes-progression.md`).
  Entity pages show inputs. System pages show the formula and the
  cross-race table (all units: damage type × armor). That table is the
  view balancing needs (`balancing-data-telemetry.md`: "keep every number
  in data").
- **Models live with their entity.** This follows the art pipeline's
  one-asset-per-entity rule and validation per asset
  (`art-animation-pipeline.md`). The asset library still exists as a
  production view. It is computed by scanning the entity folders, so there
  is no second list to maintain.
- **Studio is separate from Game.** Tasks, feedback, knowledge and the
  reference are tools for making the game, not parts of it. Keeping them in
  their own nav group keeps the game tree clean
  (`production-scope-milestones.md`, open question 6: "how progress is
  tracked in the Hub").

## 4. Where every current item goes

| Current item (route / file / UI) | New place | Reason |
|---|---|---|
| `/` cards (Game Design, Level Design, 3D Models, Reference) | `/` dashboard | The cards duplicate the nav. The dashboard shows what needs the owner, draft counts, and missing models. |
| Nav "Game Design" `/design` | Dropped (redirect to `/races`) | An umbrella label with no content of its own |
| Nav "Races" `/design/races` | `/races` | Same content |
| `/design/races/<race>` | `/races/<race>` | Same, plus buildings and hero traits |
| Race section "Description" | Race page, "Identity" | Same field |
| Race section "Worlds" (`race.worlds`) | Race page, "Appears in" (derived from maps/campaign) | The data moves to maps and the campaign (see 2.1) |
| Race section "Units" (field target `units`) | Race page, "Roster" by tier | Same target, keeps the field `units` |
| `/design/races/<race>/<unit>` | `/races/<race>/units/<unit>` | Same entity |
| Unit "Description", "Role", "Stats" | Unit page, same names | Unchanged |
| Unit "Damage calculation" | Unit page shows its inputs. The formula moves to `/systems/combat` | A global rule should not be copied into every unit |
| Unit "3D model" link | Unit page, "Model" panel (inline viewer + clips) | The point of this task |
| Unit "Compare with WBC2" | Unit page, "Reference" panel (saved pairing) | It persists instead of re-picking from a 300-row select each visit |
| Nav "Level Design" `/levels` | `/world` | Named after the object |
| `/levels/<world>` | `/world/<world>` | Same |
| World "Maps" (string array) | `/world/<world>/maps/<map>` pages | Maps get their own data |
| Nav "3D Models" `/models` | Dropped. Cross-cutting view at `/production/assets` | Models belong to entities |
| `/models/<race>` | `/production/assets?race=<race>` | Filtered view |
| `/models/<race>/<unit>` | `/races/<race>/units/<unit>#model` | Merged into the unit page |
| `content/models/` + `unit.model` path | Binaries in the entity folder (`model.glb`) | One place to rename and validate |
| Nav "Reference: WBC2" `/reference` | `/reference` under Studio | Kept as the raw library |
| Reference `units` (units-merged) | Library + unit Reference panel | |
| Reference `manual` | Removed by T002 if fully matched; otherwise library only | |
| Reference `buildings` | Library + building Reference panel (per level) | |
| Reference `spells` | Library + spell Reference panel | |
| Reference `hero-classes` | Library + hero class Reference panel | |
| Reference `hero-races` | Library + race page "Hero traits" Reference panel | |
| Reference `hero-abilities` | Library + hero class / race panels | |
| Reference `hero-skills` | Library + hero skill Reference panel | |
| Reference `items` | Library + item Reference panel | |
| `tech-tree.json` (not shown) | Race tech tree page, Reference panel | Fills the gap |
| `combat.json` (not shown) | `/systems/combat`, Reference panel | Fills the gap |
| `/reference/<dataset>/<index>` | `/reference/<dataset>/<key>` (index URL redirects) | Stable keys |
| Header "N pending" | Same; links to `/production/feedback` | Inbox added |
| Header "Update" | Same, also on the inbox | |
| Feedback dialog | Same component on every entity page | |
| `/tasks` (T011) | `/production/tasks` (alias kept) | Studio group |
| `/knowledge` (T005) | `/guide` (alias kept) + contextual "Design notes" links | Library plus links from each page |
| 404 page comment button | Dropped | Comments on a broken URL land on the root |

## 5. Pages

Every entity page uses the same frame: breadcrumb, title + Draft badge +
Comment, a **main column** (data sections, each commentable), and a **side
column** (Model, Reference, Design notes, comment history). On phones the
side column stacks below the main column. Order of the side column on
phones: Model, Comments, Reference, Design notes.

### 5.1 Home `/`
- Shows: Tasks needing the owner (T011 category "Todo by user"), pending
  comments, counts of drafts per section, entities missing a model or
  required animation clips, and a link to the latest Update log.
- Data: `/api/tasks`, `/api/feedback`, `/api/content` (computed counts).
- `content/`: none.

### 5.2 Races index `/races`
- Shows: one card per race, plus a roster matrix (rows = tiers, columns =
  races) of unit names with model status dots. This is the
  asymmetry-at-a-glance view (`factions-asymmetry.md`).
- Data: race, unit and building records.

### 5.3 Race `/races/<race>`
- Shows: Identity (description, playstyle), Economy (which resources the
  race depends on), Roster by tier (cards with thumbnail and model status),
  Buildings (list with max level), Hero traits (allowed classes, race
  ability), "Appears in" (derived), Tech tree link, Reference panel (WBC2
  race or hero race paired, side by side), Design notes
  (`factions-asymmetry.md`).
- `content/races/<race>/race.json`:
  `name, draft, description, playstyle, resources: {primary, secondary[]},
  heroClasses: [classId], abilities: [text], icon?`
  (`worlds` removed; see migration).

### 5.4 Unit `/races/<race>/units/<unit>`
- Main column: Description, Role, Stats (hits, speed, view, armor per
  damage type, damage min/max + type, range), Cost (gold, metal, crystal,
  stone), Build time, Produced by (building + level, linked), Requires
  (linked), Abilities, Upgrades that affect it.
- Side column: **Model** (inline three.js viewer; clip list with
  expected-vs-found; tri count; "No model yet" state with the export
  convention), **Reference** (saved WBC2 pairing, field-by-field table with
  the difference highlighted; or "Pair with a reference unit"), **Design
  notes** (`units-combat.md`), comment history.
- `content/races/<race>/units/<unit>/`:
  - `unit.json`: `name, draft, description, role, tier, producedBy:
    "<building>@<level>", requires: ["<building>@<level>"], cost: {gold,
    metal, crystal, stone}, buildTime, stats: {hits, speed, view, armor:
    {piercing, crushing, slashing, fire, magic}, damage: {min, max, type},
    range}, abilities: [], model: "model.glb" | null, animations: ["idle",
    "walk", "attack", "death", ...]`
  - `model.glb` (or `.gltf` + `textures/`), optional `icon.png`.
  - `damageCalculation` is removed. Non-empty text moves into `notes`.
- The `animations` default comes from the standard clip set in
  `art-animation-pipeline.md` (idle, walk, run, attack, cast, hit, death,
  work). The viewer lists the glTF clip names and marks the missing ones.

### 5.5 Building `/races/<race>/buildings/<bld>`
- Shows: a Levels table (one column per level: cost, build time, hits,
  armor, requires, unlocks units, unlocks research), Research/improvements,
  Footprint, Model per level (tabs L0..Ln), Reference panel (WBC2 building
  levels by code), Design notes (`buildings-tech-tree.md`).
- `content/races/<race>/buildings/<bld>/building.json`:
  `name, draft, description, kind: production|economy|defense|main,
  footprint: [w,h], levels: [{level, cost, buildTime, hits, armor,
  requires: [], research: [{id, name, cost, effect}], model}]`
  plus `level-0.glb`, `level-1.glb`, and so on.
- One file per building with a `levels` array keeps the upgrade path
  readable in one place. Feedback can target `levels.2.cost.gold`.

### 5.6 Tech tree `/races/<race>/tech-tree`
- Shows: columns by tier. Nodes are building levels and units, edges come
  from `requires` and `producedBy`. Unresolved references are shown in red
  (the validator catches them too). A Reference panel shows WBC2
  `tech-tree.json` for the paired race.
- Data: computed. `content/`: none.

### 5.7 Heroes `/heroes`, class, skill, item
- `/heroes`: hero system rules (level cap, XP curve link, stats
  STR/DEX/INT/CHA meanings, death rule) from `systems/progression.json`, a
  class index, skills and items lists. Design notes:
  `heroes-progression.md`.
- Class page: stat caps, primary stats, abilities per level, allowed races,
  magic schools allowed, Reference panel (WBC2 class).
- Skill page: effect per level (formula + table). Item page: slot, effect,
  source (drop/reward/craft), multiplayer flag.
- `content/heroes/classes/<class>/class.json`,
  `content/heroes/skills/<skill>.json`,
  `content/heroes/items/<item>/item.json` (+ `icon.png`, optional model).

### 5.8 Magic `/magic`, school, spell
- `/magic`: rules (mana, cooldowns, mastery levels, counter-magic) from
  `systems/magic.json`, school cards. Design notes: `magic.md`.
- School page: mastery levels and what each opens, spells grouped by
  level, which classes and races can learn it.
- Spell page: cost, cooldown, target, effect per mastery, VFX asset slot,
  Reference panel (WBC2 spell by school+id).
- `content/magic/<school>/school.json`,
  `content/magic/<school>/spells/<spell>/spell.json` (+ `icon.png`,
  `vfx.glb` later).

### 5.9 World, maps, campaign
- `/world`: world cards + campaign entry. Design notes:
  `maps-world-campaign.md`, `fog-of-war.md`.
- World page: setting, biome/tile set, maps.
- Map page: preview image, size, player slots, start positions, resource
  nodes summary, races present, mode (skirmish/mission), Comment.
- Campaign page: regions (name, world, map, owner race, reward), mission
  order. Text list first; a graphic map comes later.
- `content/world/<world>/world.json`,
  `content/world/<world>/maps/<map>/{map.json, preview.png}`,
  `content/world/campaign.json`.

### 5.10 Systems `/systems/<system>`
- One page per system: **economy** (resources, roles, mine rules, income
  numbers), **combat** (damage types, armor model, formula, cross-race
  matrix of all units by damage type and armor), **progression** (XP curve,
  level cap, stat gains), **population** (cap/upkeep, if adopted). Magic
  rules live on `/magic`.
- Each page shows: Rules (commentable fields), computed tables from the
  entities, a Reference panel (`combat.json` for combat), and the matching
  Design guide page summary + "Open questions" (from the knowledge page).
- `content/systems/<system>.json`: e.g. combat
  `{damageTypes: [], armorModel: "percent|flat|table", formula: "text",
  table: {...}}`.

### 5.11 Production
- **Tasks** (`/production/tasks`): T011 board unchanged.
- **Feedback inbox** (`/production/feedback`): every comment, with filters
  (pending/done, section, entity), a link to its target page, the Update
  button and the last run log name.
- **Asset library** (`/production/assets`): a table of every binary under
  `content/` (path, owner entity link, type, size, tri count and clips for
  glTF, validation status). Filters by race and status. Computed by
  scanning; nothing new in `content/`.

### 5.12 Design guide `/guide` (T005)
- T005's index and pages, unchanged. Each knowledge page gets an optional
  front matter field `sections: [races, units, systems/combat, ...]`. Entity
  and system pages list the matching pages under "Design notes".

### 5.13 Reference library `/reference`
- Raw WBC2 tables (post-T002), plus the two nested datasets (`tech-tree`,
  `combat`) rendered as grouped tables. Record URLs use stable keys.

## 6. WBC2 reference placement

- **Panel next to each entity**: the side column "Reference (WBC2)" shows
  the paired record(s) field by field against the Warlords values, with
  differences highlighted. If nothing is paired, the panel offers a picker
  filtered to the matching dataset (units for a unit, buildings for a
  building, and so on).
- **The pairing is stored outside `content/`**, in
  `reverse-engineering/comparisons.json` (versioned):
  `{"races/humans/units/u1/unit.json": ["units:AHDX"], ...}`. Warlords
  content never contains a WBC2 name, code or file reference, and
  `content/` stays clean for export. The Hub joins the two at read time.
- **The panel is visually marked as external**: a "WBC2 reference, do not
  copy names or art" label, a muted style, and icons only inside the panel.
  Nothing from the panel is offered as a pre-fill for Warlords fields.
- **Stable keys** replace row indices: units and buildings by `code`,
  spells by `school/id`, hero classes and races by name slug, abilities by
  `owner/name`, skills by `skill`, items by `id`. Reference comment targets
  become `reverse-engineering/extracted/<file>.json#<key>`.
- The Update agent keeps ignoring reference targets (README: "Reference and
  collection comments stay pending for manual review").

## 7. Migration plan (Codex tasks)

Order: T002 → T011 → T005 → T008 (already planned), then the tasks below.
Every task follows `tdd`, runs `npm test` and `npm run test:e2e`, and has
critics `critic-ui` plus those listed. IDs are placeholders.

| ID | Goal | Scope | Depends on | Tests (written first) |
|---|---|---|---|---|
| T0a | Split `hub/public/app.js` into a router table + one module per page (`hub/public/pages/*.js`, `components/*.js`). No behaviour change. Add stub pages ("coming soon") for every new route, so later tasks edit only their own module. | `hub/public/**`, `hub/test/**`, `hub/e2e/**` | T005, T008 | Unit: router resolves every old and new route to a page id. E2E: existing suite green unchanged. |
| T0b | Content schema v2 + validator: JSON schemas per entity, `npm run validate-content`, cross-reference checks (`producedBy`, `requires`, `heroClasses`, school ids), and stable reference key function. Not wired to the loader yet. Critics: critic-data. | `hub/server/schema/**`, `hub/server/reference-keys.js`, `hub/package.json`, `hub/test/**` | T002, T005 | Valid fixture passes. Each broken reference, unknown field and bad id fails with its path. Key function: same row → same key across re-ordered fixtures, and duplicate key detection. |
| T0c | **Atomic layout switch.** `hub/scripts/migrate-content-v2.js` moves the files (`git mv`), rewrites feedback targets, drops `damageCalculation` (non-default text → `notes`) and `race.worlds` (list written to the migration report for the campaign file). It switches `loadContent`/`validTarget` to v2 (nested dotted fields, arrays by index), updates the Update hook edit scopes to `Edit(/content/races/**/*.json)`, `.../heroes/**/*.json`, `.../magic/**/*.json`, `.../world/**/*.json`, `.../systems/*.json`, and updates `hub/README.md` "Design content". Critics: critic-data, critic-security. | `content/races/**`, `content/units/**`, `content/worlds/**`, `content/world/**`, `content/models/**`, `content/feedback/**`, `hub/scripts/**`, `hub/server/files.js`, `hub/server/index.js`, `hub/server/update-hook.js`, `hub/test/**`, `hub/README.md` | T0b | Fixtures with one comment of each old target kind (race, race `units`, unit field, `stats.x`, world, `content/models/` collection, reference `#index`) → all pass `validTarget` after migration and keep `id`, `status` and timestamps. The script is idempotent (second run makes no changes) and has `--dry-run`. Update-hook test: allowed tools list matches the new scopes, with no `.glb` edits. |
| T0d | Navigation shell (Game / Studio groups, header search placeholder), Home dashboard, Races index, Race and Unit pages with inline model viewer and clip check, and redirects for every old URL (301 from the server). | `hub/public/pages/{home,races,race,unit}.js`, `hub/public/components/{nav,model-panel}.js`, `hub/public/index.html`, `hub/public/style.css`, `hub/public/viewer.js`, `hub/server/index.js` (routes), `hub/e2e/**` | T0a, T0c | E2E: each old URL redirects to its new URL. The unit page shows a fixture `.glb` and lists a missing clip. A comment on `stats.armor.fire` creates a file with that target. Phone-width screenshot has no horizontal scroll. |
| T0e | Building page (levels, model per level) + computed tech tree page. | `hub/public/pages/{building,tech-tree}.js`, `hub/server/files.js` (tree builder only), `hub/test/**`, `hub/e2e/**` | T0d | Unit: tree builder from fixtures, including an unresolved `requires` error. E2E: a level tab switches the model, and a comment on `levels.1.cost.gold`. |
| T0f | Heroes (index, class, skill, item) and Magic (index, school, spell) pages. | `hub/public/pages/{heroes,hero-class,hero-skill,item,magic,school,spell}.js`, `hub/e2e/**` | T0d | E2E per page type with fixtures; empty states when a section has no content. |
| T0g | World, map and campaign pages. | `hub/public/pages/{world,map,campaign}.js`, `hub/e2e/**` | T0d | E2E: map preview, "races present" links, campaign region links. |
| T0h | Systems pages with computed cross-race tables, plus "Design notes" from the knowledge `sections` field. Claude adds `sections` to `content/knowledge/*.md` in a separate small commit. | `hub/public/pages/{systems,system}.js`, `hub/public/components/design-notes.js`, `hub/server/files.js` (knowledge index field only), `hub/test/**`, `hub/e2e/**` | T0d | Unit: knowledge index returns `sections`. E2E: the combat page lists every fixture unit with its damage type; the unit page shows the `units-combat` note link. |
| T0i | Reference panel component + `reverse-engineering/comparisons.json` + pairing UI + library on stable keys (`/reference/<ds>/<key>`, index URLs redirect) + `tech-tree`/`combat` rendering. Critics: critic-data, critic-gameplay. | `hub/public/components/reference-panel.js`, `hub/public/pages/reference*.js`, `hub/server/files.js` (comparisons read/write), `hub/server/index.js` (routes), `reverse-engineering/comparisons.json`, `hub/test/**`, `hub/e2e/**` | T0d, T002 | Unit: the pairing write never touches `content/`, and a content scan finds no WBC2 code or name pattern. E2E: pair a fixture unit, reload, see the panel; an old `#index` URL redirects to `#key`. |
| T0j | Production: tasks board moved under `/production/tasks` (alias `/tasks`), feedback inbox, asset library scanner. | `hub/public/pages/{production,feedback,assets}.js`, `hub/server/files.js` (asset scan), `hub/server/index.js` (routes), `hub/test/**`, `hub/e2e/**` | T0d, T011 | Unit: the asset scan lists fixture binaries with their owner entity and glTF clip names. E2E: the inbox filters pending, and the asset row links to its unit. |

Notes on the plan:

- **Why T0c is one task.** Moving files without switching the loader, or
  the reverse, breaks the live Hub and the Update agent in between. The
  move, loader, `validTarget`, hook scopes and feedback rewrite merge
  together.
- **How old comments stay valid.** The script rewrites `target.path` and
  adds `target.legacy: {path, field}` to every comment it changes, so the
  history is auditable. Mapping:
  `races/<r>.json` → `races/<r>/race.json` (field `units` kept; field
  `worlds` → whole record);
  `units/<r>/<u>.json` → `races/<r>/units/<u>/unit.json` (field `model`
  kept; `damageCalculation` → `notes`);
  `worlds/<w>.json` → `world/<w>/world.json`;
  `content/worlds/` → `content/world/`;
  `content/models/` → `content/races/`;
  `reverse-engineering/extracted/<f>#<n>` → `#<key>` (resolved against the
  current extraction; unresolved ones keep the index and get a note).
  `content/feedback/update-request.json` is not touched.
- **After T011 and T005.** Both are kept as pages (Tasks, Guide), so T0a
  only moves their code into modules. Their URLs stay as aliases.
- **Parallel work.** After T0d, the tasks T0e, T0f, T0g, T0h and T0j edit
  disjoint page modules. The shared files (`hub/server/files.js`,
  `hub/server/index.js`) appear in T0e, T0h, T0i and T0j, so those run in
  sequence or list each other under `depends_on`. T0f and T0g can run
  beside any of them.
- **Content seeding is not in these tasks.** Buildings, heroes, magic,
  maps and systems JSON for Warlords are design work (critic-gameplay),
  scheduled separately. Pages show empty states until then.
- **Docs.** T0c updates `hub/README.md`. After T0d, the coordinator updates
  the `content/` line in `AGENTS.md` "Structure".

## 8. Open questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Are heroes and magic schools tied to races, or shared across races? | Shared top-level sections (Heroes, Magic). Race pages list the allowed classes and schools. This works with either answer, and the decision can wait (`factions-asymmetry.md`, open questions). |
| Q2 | One file per building with a `levels` array, or one file per level? | One `building.json` with `levels[]`, plus a model file per level. The upgrade path stays readable, and comments target `levels.N.<field>`. |
| Q3 | Should the pairing with WBC2 records be stored inside or outside `content/`? | Outside, in `reverse-engineering/comparisons.json`. `content/` stays 100% Warlords. |
| Q4 | The seed units `black-mage`, `red-mage`, `white-mage` (and `knight`, `peasant`) copy WBC2 Human unit names. Rename them? | Rename the three mages now with Warlords names (a separate design task, before T0c so the migration moves the final names). Keep generic nouns such as Knight and Peasant only if you accept common words. My judgement: acceptable. |
| Q5 | Keep the raw WBC2 tables as a library page? | Yes, under Studio, below the game sections. It is the source for pairing and for RE checks. |
| Q6 | What is a "world": a setting/biome that holds maps, or a campaign region? | A setting with maps. Campaign regions live in `world/campaign.json` and point to maps. `race.worlds` is dropped and "Appears in" is derived from maps and the campaign. |
| Q7 | Rename `/levels` to `/world`, and is "World" (singular) acceptable? | Yes, `/world`. Old URLs redirect permanently, since the redirects cost little. |
| Q8 | Where does the knowledge base live: its own section, or spread into the systems pages? | Both: the T005 library stays as "Design guide", and each page gets a `sections` front matter field so entity and system pages link to it. |
| Q9 | What does the asset library cover? | Every binary under `content/` (models, textures, icons, previews), computed by scan. No separate asset list. Audio when it exists. |
| Q10 | Shared rigs and animation sets (one per body type, `art-animation-pipeline.md`): where? | `content/shared/rigs/<body-type>/`, created with the first rigged unit. Units list their rig in `unit.json` (`rig`). |
| Q11 | Binaries in Git: plain Git or Git LFS for `.glb` and textures? | Plain Git until the GitHub remote exists. Enable LFS for `*.glb`, `*.png` under `content/` when the remote is created (T0c can add `.gitattributes`). |
| Q12 | Should Systems include "population" (cap, upkeep, leadership)? | Add the page only once the economy decision is made (`economy-resources.md`, open question on population). Until then, no stub. |
