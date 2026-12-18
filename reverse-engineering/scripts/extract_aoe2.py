#!/usr/bin/env python3
"""Extract an Age of Empires II DE reference from the installed game (read-only).

Usage (from the repository root):
  reverse-engineering/.venv/bin/python reverse-engineering/scripts/extract_aoe2.py \
      [--install ~/.local/share/Steam/steamapps/common/AoE2DE] \
      [--out reverse-engineering/extracted/aoe2] [--no-art]

Reads resources/_common/dat/empires2_x2_p1.dat (through genieutils-py),
resources/en/strings/key-value/key-value-strings-utf8.txt,
resources/_common/dat/civilizations.json and CivTechTrees/*.json, and the
widgetui/ layout files and textures. Writes units.json, buildings.json,
techs.json, civs.json, icons/ and ui/ under --out. Never writes to the install.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_INSTALL = Path.home() / ".local/share/Steam/steamapps/common/AoE2DE"
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "extracted" / "aoe2"

_STRING_LINE = re.compile(r'^(\d+)\s+"(.*)"\s*$')


def parse_strings(text):
    """Numbered lines `<id> "<text>"` of a key-value string table."""
    strings = {}
    for line in text.splitlines():
        match = _STRING_LINE.match(line.strip())
        if match:
            strings[int(match.group(1))] = match.group(2).replace('\\"', '"')
    return strings


def plain(text):
    """Help text without <b>/<i> markup and with line breaks as spaces."""
    text = re.sub(r"<[^<>]*>", "", text.replace("\\n", " "))
    text = re.sub(r"\(\s*\)", "", text)  # "(<cost>)" placeholders the game fills in
    return re.sub(r"\s+", " ", text).strip()


# widgetui/*.json lay out a 3840x2160 screen. A ViewPort puts the corner (or
# centre) named by `alignment` at (xorigin, yorigin) of its parent's box; an
# Anchor only moves the origin of its children.
SCREEN = (3840, 2160)
_SHIFT = {"Left": 0, "Top": 0, "Centre": 0.5, "Right": 1, "Bottom": 1}


def _place(parent, origin, size, alignment):
    vertical, horizontal = re.match(r"(Top|Centre|Bottom)(Left|Centre|Right)", alignment or "TopLeft").groups()
    x = parent[0] + origin[0] - size[0] * _SHIFT[horizontal]
    y = parent[1] + origin[1] - size[1] * _SHIFT[vertical]
    return [round(x), round(y), size[0], size[1]]


def _walk(document):
    """Yield (name path, box or None, widget) for a widgetui collection, parents first."""
    collection = document["Collection"]
    view = collection["ViewPort"]
    root = _place([0, 0], (view["xorigin"], view["yorigin"]), (view["width"], view["height"]), view.get("alignment"))
    yield collection["Name"], root, collection

    def walk(widgets, origin, path, top):
        for item in widgets:
            widget = item["Widget"]
            name = path + "/" + widget.get("Name", "?")
            view = widget.get("ViewPort")
            if view:
                x = view["xorigin"]
                # The selection panel slides out from behind the command panel; show it open.
                if top and widget.get("Name") == "BackgroundRight" and "xopen" in collection:
                    x = collection["xopen"]
                box = _place(origin, (x, view["yorigin"]), (view["width"], view["height"]), view.get("alignment"))
                yield name, box, widget
                yield from walk(widget.get("ChildWidgets", []), box, name, False)
            else:
                anchor = widget.get("Anchor", {})
                yield name, None, widget
                yield from walk(widget.get("ChildWidgets", []),
                                [origin[0] + anchor.get("xorigin", 0), origin[1] + anchor.get("yorigin", 0)], name, False)

    yield from walk(collection.get("Widgets", []), root, collection["Name"], True)


def layout(document):
    """Absolute boxes [x, y, w, h] of every sized widget, keyed by name path."""
    boxes = {}
    for name, box, _ in _walk(document):
        if box is not None:
            boxes.setdefault(name, box)
    return boxes


# Names for the class and armour-class numbers of the data file. The game
# files do not name them; these follow Advanced Genie Editor (community tool).
AGES = {1: "Dark Age", 2: "Feudal Age", 3: "Castle Age", 4: "Imperial Age"}
RESOURCES = {0: "food", 1: "wood", 2: "stone", 3: "gold"}
UNIT_CLASSES = dict(enumerate([
    "Archer", "Artifact", "Trade Boat", "Building", "Civilian", "Ocean Fish", "Infantry", "Berry Bush",
    "Stone Mine", "Prey Animal", "Predator Animal", "Miscellaneous", "Cavalry", "Siege Weapon", "Terrain",
    "Tree", "Tree Stump", "Healer", "Monk", "Trade Cart", "Transport Boat", "Fishing Boat", "Warship",
    "Conquistador", "War Elephant", "Hero", "Elephant Archer", "Wall", "Phalanx", "Domestic Animal", "Flag",
    "Deep Sea Fish", "Gold Mine", "Shore Fish", "Cliff", "Petard", "Cavalry Archer", "Doppelganger", "Bird",
    "Gate", "Salvage Pile", "Resource Pile", "Relic", "Monk with Relic", "Hand Cannoneer",
    "Two Handed Swordsman", "Pikeman", "Scout Cavalry", "Ore Mine", "Farm", "Spearman", "Packed Unit",
    "Tower", "Boarding Boat", "Unpacked Siege Unit", "Ballista", "Raider", "Cavalry Raider", "Livestock",
    "King", "Misc Building", "Controlled Animal",
]))
ARMOR_CLASSES = {
    1: "Infantry", 2: "Turtle Ships", 3: "Base Pierce", 4: "Base Melee", 5: "War Elephants", 8: "Cavalry",
    11: "All Buildings", 13: "Stone Defense", 14: "Predator Animals", 15: "Archers",
    16: "Ships, Camels, Saboteurs", 17: "Rams", 18: "Trees", 19: "Unique Units", 20: "Siege Weapons",
    21: "Standard Buildings", 22: "Walls and Gates", 23: "Gunpowder Units", 24: "Boars", 25: "Monks",
    26: "Castles", 27: "Spearmen", 28: "Cavalry Archers", 29: "Eagle Warriors", 30: "Camels",
    34: "Fishing Ships", 35: "Mamelukes", 36: "Heroes and King",
}
_KINDS = {"Unit": "unit", "Tech": "tech", "Building": "building"}


def tech_tree_index(trees):
    """{(kind, id): {age, building, civs}} from CivTechTrees/*.json keyed by civilisation name."""
    index = {}
    for civ, tree in trees.items():
        for node in tree.get("civ_techs_buildings", []) + tree.get("civ_techs_units", []):
            kind = _KINDS.get(node.get("Use Type"))
            if kind is None:
                continue
            entry = index.setdefault((kind, node["Node ID"]),
                                     {"age": node.get("Age ID"), "building": node.get("Building ID"), "civs": []})
            if node.get("Node Status") != "NotAvailable":
                entry["civs"].append(civ)
    for entry in index.values():
        entry["civs"].sort()
    return index


def _number(value):
    value = round(float(value), 2)
    return int(value) if value == int(value) else value


def _cost(costs):
    return {RESOURCES[c.type]: c.amount for c in costs if c.type in RESOURCES and c.amount > 0}


def _classes(pairs):
    return {ARMOR_CLASSES.get(p.class_, f"class {p.class_}"): p.amount for p in pairs if p.class_ >= 0}


def _name(strings, string_id):
    """English name, or None for missing and placeholder ("???") strings."""
    text = strings.get(string_id)
    return text if text and re.search(r"[^\W\d_]", text) else None


def _help(strings, help_id):
    """Help text; the data file stores help ids 79000 above the string table id (105083 -> 26083)."""
    return plain(strings.get(help_id) or strings.get(help_id - 79000) or "")


def unit_record(unit, strings, tree, names):
    """One unit (type 70) as a reference row, or None when it has no English name or no way to make it."""
    name = _name(strings, unit.language_dll_name)
    creatable = unit.creatable
    places = [p for p in (creatable.train_locations if creatable else []) if p.unit_id >= 0]
    node = tree.get(("unit", unit.id))
    if not name or not (places or node):
        return None
    combat = unit.type_50
    place = places[0] if places else None
    building = place.unit_id if place else node["building"]
    record = {
        "id": unit.id,
        "name": name,
        "internal_name": unit.name,
        "class": UNIT_CLASSES.get(unit.class_, f"class {unit.class_}"),
        "age": AGES.get(node["age"]) if node else None,
        "building": names.get(building),
        "hp": unit.hit_points,
        "attack": combat.displayed_attack if combat else None,
        "melee_armor": combat.displayed_melee_armour if combat else None,
        "pierce_armor": creatable.displayed_pierce_armour if creatable else None,
        "range": _number(combat.displayed_range) if combat else None,
        "min_range": _number(combat.min_range) if combat else None,
        "reload_time": _number(combat.displayed_reload_time) if combat else None,
        "accuracy": combat.accuracy_percent if combat else None,
        "speed": _number(unit.speed) if unit.speed is not None else None,
        "line_of_sight": _number(unit.line_of_sight),
        "garrison": unit.garrison_capacity,
        "cost": _cost(creatable.resource_costs) if creatable else {},
        "train_time": place.train_time if place else None,
        "attacks": _classes(combat.attacks) if combat else {},
        "armors": _classes(combat.armours) if combat else {},
        "civs": node["civs"] if node else [],
        "in_tech_tree": node is not None,
        "description": _help(strings, unit.language_dll_help),
        "icon_id": unit.icon_id,
    }
    return record


def building_record(unit, strings, tree, names):
    """One building (type 80) as a reference row, or None when it has no English name or no way to build it."""
    name = _name(strings, unit.language_dll_name)
    creatable = unit.creatable
    places = [p for p in (creatable.train_locations if creatable else []) if p.unit_id >= 0]
    node = tree.get(("building", unit.id))
    if not name or not (places or node):
        return None
    combat = unit.type_50
    place = places[0] if places else None
    size = f"{_number(unit.collision_size_x * 2)} × {_number(unit.collision_size_y * 2)}"
    return {
        "id": unit.id,
        "name": name,
        "internal_name": unit.name,
        "age": AGES.get(node["age"]) if node else None,
        "hp": unit.hit_points,
        "attack": (combat.displayed_attack or None) if combat else None,
        "range": (_number(combat.displayed_range) or None) if combat else None,
        "melee_armor": combat.displayed_melee_armour if combat else None,
        "pierce_armor": creatable.displayed_pierce_armour if creatable else None,
        "line_of_sight": _number(unit.line_of_sight),
        "garrison": unit.garrison_capacity,
        "size": size,
        "cost": _cost(creatable.resource_costs) if creatable else {},
        "build_time": place.train_time if place else None,
        "built_by": names.get(place.unit_id) if place else None,
        "armors": _classes(combat.armours) if combat else {},
        "civs": node["civs"] if node else [],
        "in_tech_tree": node is not None,
        "description": _help(strings, unit.language_dll_help),
        "icon_id": unit.icon_id,
    }


def tech_record(tech_id, tech, strings, tree, names, tech_names, civ_names):
    """One technology as a reference row, or None when it has no English name or no place to research it."""
    name = _name(strings, tech.language_dll_name)
    places = [p for p in tech.research_locations if p.location_id >= 0]
    node = tree.get(("tech", tech_id))
    if not name or not (places or node):
        return None
    place = places[0] if places else None
    required = [t for t in tech.required_techs if t >= 0]
    return {
        "id": tech_id,
        "name": name,
        "age": AGES.get(node["age"]) if node else None,
        "building": names.get(place.location_id if place else node["building"]),
        "cost": _cost(tech.resource_costs),
        "research_time": place.research_time if place else None,
        "requires": [tech_names.get(t, f"tech {t}") for t in required],
        "unique_to": civ_names[tech.civ] if 0 < tech.civ < len(civ_names) else None,
        "civs": node["civs"] if node else [],
        "description": _help(strings, tech.language_dll_help),
        "icon_id": tech.icon_id,
    }


def civ_text(text):
    """Civilisation description with its line breaks kept and markup removed."""
    lines = re.sub(r"<[^<>]*>", "", text.replace("\\n", "\n")).split("\n")
    return "\n".join(line.strip() for line in lines).strip()


def civ_record(civ_id, entry, strings, tech_names, unit_names):
    """One civilisation from civilizations.json."""
    description = civ_text(strings.get(entry.get("tech_tree_description_string_id"), ""))
    units = [unit_names.get(entry.get(k)) for k in ("unique_unit_id", "elite_unique_unit_id")]
    techs = [tech_names.get(entry.get(k)) for k in ("unique_tech_id_1", "unique_tech_id_2")]
    return {
        "id": civ_id,
        "name": strings.get(entry.get("name_string_id")) or entry["internal_name"],
        "key": entry["tech_tree_name"].lower(),
        "hud_style": entry.get("hud_style", "").removeprefix("Civ") or None,
        "era": entry.get("era"),
        "summary": description.split("\n", 1)[0] if description else None,
        "description": description or None,
        "unique_units": [name for name in units if name],
        "unique_techs": [name for name in techs if name],
    }


def material_files(document):
    """{material name: texture file relative to widgetui/} from widgetui/materials.json."""
    atlas = {}
    for item in document.get("AtlasTextures", []):
        for texture in item["AtlasDef"].get("Textures", []):
            atlas[texture["RefName"]] = texture["FileName"]
    textures = {item["TextureDef"]["Name"]: item["TextureDef"]["FileName"] for item in document.get("GlobalTextures", [])}
    files = {}
    for item in document.get("Materials", []):
        material = item["MaterialDef"]
        ref = material.get("TextureRef")
        file = atlas.get(ref) if material.get("Type") == "Atlas" else textures.get(ref)
        if file:
            files[material["Name"]] = file
    return files


def civ_material(name, style):
    """The panels name a civilisation style (CivAsia...); swap it for another one."""
    return re.sub(r"^Civ[A-Z][a-z]+", "Civ" + style, name) if name.startswith("Civ") else name


HUD_PANELS = ["resourcepanel", "menupanel", "commandpanel", "mappanel"]
# Widgets that only show in some states (replays, stat icons, flashes, multiple selection) stay out of the picture.
_HIDDEN = re.compile(r"Replay|StatIcon|StatTables|Collapse|Expand|Flash|HP|Charge|Progress|CivEmblem|GroupButtons"
                     r"|ObjectImage|AgeBar")
_DRAWN = {"Base", "Button", "CommandButton"}
WORLD = (58, 78, 46, 255)
# Materials the game sets at run time; stand-ins show the Dark Age state.
_STAND_INS = {"AgeupCastleAge": "Civ{style}ShieldDarkAgeNormal"}


def _material(widget):
    states = widget.get("StateMaterials") or {}
    first = states.get("StateNormal") or states.get("UserState0") or {}
    return first.get("Material") if isinstance(first, dict) else None


def compose_hud(widgetui, panels=HUD_PANELS, style="West", scale=0.5, read=None, overlays=None, texts=None, font=None):
    """Draw the in-game panels at their layout boxes on an empty world; return (image, boxes).

    overlays maps a widget path to an image drawn in its box (an example selection);
    texts maps a label path to its text (labels otherwise show the sample text of the layout file).
    """
    from PIL import Image, ImageDraw, ImageFont

    read = read or (lambda path: Image.open(path).convert("RGBA"))
    overlays, texts = overlays or {}, texts or {}
    widgetui = Path(widgetui)
    files = material_files(json.loads((widgetui / "materials.json").read_text(encoding="utf-8-sig")))
    canvas = Image.new("RGBA", SCREEN, WORLD)
    labels = []
    boxes = {}

    def paste(texture, x, y, w, h):
        canvas.alpha_composite(texture.resize((w, h)), (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))

    for panel in panels:
        document = json.loads((widgetui / (panel + ".json")).read_text(encoding="utf-8-sig"))
        for name, box, widget in _walk(document):
            if box is None:
                continue
            boxes.setdefault(name, box)
            if name in overlays:
                paste(overlays[name].convert("RGBA"), *box)
                continue
            if widget.get("Type") == "Label" and not _HIDDEN.search(name) and "Flight" not in name:
                text = texts.get(name, widget.get("Text"))
                if text:
                    style_ = (widget.get("StateMaterials") or {}).get("StateNormal", {}).get("Font") or {}
                    color = style_.get("TextColor") or {"r": 1, "g": 1, "b": 1}
                    color = tuple(round(color[c] * 255) for c in "rgb")
                    labels.append((box, str(text), style_.get("PointSize", 34), widget.get("TextAnchor", "TopLeft"), color))
                continue
            material = _material(widget)
            if widget.get("Type") not in _DRAWN or not material or _HIDDEN.search(name):
                continue
            material = _STAND_INS.get(material, material).format(style=style)
            file = files.get(civ_material(material, style)) or files.get(material)
            if not file or not (widgetui / file).is_file():
                continue
            image = widget.get("Image")
            x, y, w, h = box
            if image:  # a texture smaller than its viewport, placed inside it
                x, y, w, h = _place([x, y], (image["xorigin"], image["yorigin"]), (image["width"], image["height"]),
                                    image.get("alignment"))
            paste(read(widgetui / file), x, y, w, h)
    draw = ImageDraw.Draw(canvas)
    for (x, y, w, h), text, size, anchor, color in labels:
        face = ImageFont.truetype(str(font), size) if font else ImageFont.load_default(size)
        right = anchor.endswith("Right")
        middle = anchor.startswith("Centre")
        draw.text((x + w if right else x, y + h / 2 if middle else y), text, font=face,
                  anchor=("r" if right else "l") + ("m" if middle else "a"), fill=color,
                  stroke_width=2 if sum(color) > 384 else 0, stroke_fill="black")
    size = (round(SCREEN[0] * scale), round(SCREEN[1] * scale))
    return canvas.resize(size, Image.LANCZOS).convert("RGB"), boxes


# --- whole-install extraction (needs genieutils-py, see reverse-engineering/README.md) ---

ICON_FOLDERS = {"units": "units", "buildings": "buildings", "techs": "tech"}
ICON_SIZE = 96
TOWN_CENTER = 109
STRING_FILES = ["key-value-strings-utf8.txt", "key-value-paphos-strings-utf8.txt"]


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _icon(widgetui, kind, icon_id):
    if icon_id is None or icon_id < 0:
        return None
    matches = sorted((widgetui / "textures" / "ingame" / ICON_FOLDERS[kind]).glob(f"{icon_id:03d}_*"))
    return matches[0] if matches else None


def _save_icon(source, target):
    from PIL import Image

    target.parent.mkdir(parents=True, exist_ok=True)
    Image.open(source).convert("RGBA").resize((ICON_SIZE, ICON_SIZE), Image.LANCZOS).save(target)


def _command_overlays(units, techs, tree, widgetui, building, civ="Britons"):
    """Icons of what a building makes for one civilisation, at their command-grid buttons (1-15, five per row)."""
    from PIL import Image

    def available(kind, key):  # units must be in the civilisation's tree; age-up techs are not tree nodes
        node = tree.get((kind, key))
        return civ in node["civs"] if node else kind == "tech"

    choices = {}
    for unit in units:
        if unit is None or unit.type != 70 or not unit.creatable:
            continue
        for place in unit.creatable.train_locations:
            if place.unit_id == building and 1 <= place.button_id <= 15 and available("unit", unit.id):
                age = (tree.get(("unit", unit.id)) or {}).get("age") or 9
                choices.setdefault(place.button_id, []).append((age, unit.id, "units", unit.icon_id))
    for tech_id, tech in enumerate(techs):
        for place in tech.research_locations:
            if place.location_id == building and 1 <= place.button_id <= 15 and available("tech", tech_id):
                age = (tree.get(("tech", tech_id)) or {}).get("age") or 9
                choices.setdefault(place.button_id, []).append((age, tech_id, "techs", tech.icon_id))
    overlays = {}
    for button, options in choices.items():
        _, _, kind, icon_id = min(options)
        file = _icon(widgetui, kind, icon_id)
        if file:
            row, column = divmod(button - 1, 5)
            overlays[f"CommandPanel/BackgroundLeft/Buttons/Button{column + 1}{row + 1}"] = Image.open(file)
    return overlays


def extract(install, out, art=True):
    try:
        from genieutils.datfile import DatFile
    except ImportError:
        sys.exit("genieutils-py is missing: python3 -m venv --system-site-packages reverse-engineering/.venv && "
                 "reverse-engineering/.venv/bin/pip install genieutils-py")
    install, out = Path(install), Path(out)
    resources = install / "resources"
    dat_folder = resources / "_common" / "dat"
    widgetui = install / "widgetui"
    strings = {}
    for name in reversed(STRING_FILES):
        path = resources / "en" / "strings" / "key-value" / name
        if path.is_file():
            strings.update(parse_strings(path.read_text(encoding="utf-8")))

    civ_entries = _read_json(dat_folder / "civilizations.json")["civilization_list"]
    civ_names = [strings.get(entry.get("name_string_id")) or entry["internal_name"] for entry in civ_entries]
    trees = {}
    for civ_name, entry in zip(civ_names[1:], civ_entries[1:]):
        path = dat_folder / "CivTechTrees" / (entry["tech_tree_name"] + ".json")
        if path.is_file():
            trees[civ_name] = _read_json(path)
    tree = tech_tree_index(trees)

    print("Parsing empires2_x2_p1.dat (about 15 s)...", file=sys.stderr)
    data = DatFile.parse(str(dat_folder / "empires2_x2_p1.dat"))
    units = data.civs[0].units  # Gaia's copy: the base stats before civilisation bonuses
    names = {u.id: strings.get(u.language_dll_name) for u in units if u is not None}
    names = {k: v for k, v in names.items() if v}
    tech_names = {i: strings.get(t.language_dll_name) or t.name for i, t in enumerate(data.techs)}

    unit_rows = [r for u in units if u is not None and u.type == 70 for r in [unit_record(u, strings, tree, names)] if r]
    building_rows = [r for u in units if u is not None and u.type == 80
                     for r in [building_record(u, strings, tree, names)] if r]
    tech_rows = [r for i, t in enumerate(data.techs)
                 for r in [tech_record(i, t, strings, tree, names, tech_names, civ_names)] if r]
    civ_rows = [civ_record(i, entry, strings, tech_names, names)
                for i, entry in enumerate(civ_entries) if i > 0 and entry.get("era") != "hidden"]

    out.mkdir(parents=True, exist_ok=True)
    if art:
        for kind, rows in (("units", unit_rows), ("buildings", building_rows), ("techs", tech_rows)):
            for row in rows:
                source = _icon(widgetui, kind, row["icon_id"])
                if source:
                    target = out / "icons" / kind / f"{row['icon_id']}.png"
                    if not target.exists():
                        _save_icon(source, target)
                    row["icon"] = f"icons/{kind}/{row['icon_id']}.png"
        for row, entry in zip(civ_rows, [e for i, e in enumerate(civ_entries) if i > 0 and e.get("era") != "hidden"]):
            emblem = entry.get("emblem_image_path")
            source = resources / "_common" / "wpfg" / emblem.lstrip("/") if emblem else None
            if source and source.is_file():
                _save_icon(source, out / "icons" / "civs" / f"{row['key']}.png")
                row["icon"] = f"icons/civs/{row['key']}.png"
        write_ui(widgetui, out / "ui", units, data.techs, tree, names, resources)

    for name, rows in (("units", unit_rows), ("buildings", building_rows), ("techs", tech_rows), ("civs", civ_rows)):
        rows.sort(key=lambda row: (row["name"].lower(), row["id"]))
        (out / (name + ".json")).write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest = {
        "game": "Age of Empires II: Definitive Edition",
        "data_version": data.version,
        "build": _steam_build(install),
        "counts": {"units": len(unit_rows), "buildings": len(building_rows), "techs": len(tech_rows),
                   "civs": len(civ_rows)},
        "stats_from": "Gaia (civilisation 0) unit table: base values before civilisation bonuses and upgrades",
    }
    (out / "index.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return manifest


def _steam_build(install):
    manifest = install.parent.parent / "appmanifest_813780.acf"
    try:
        match = re.search(r'"buildid"\s+"(\d+)"', manifest.read_text(encoding="utf-8"))
    except OSError:
        return None
    return match.group(1) if match else None


def write_ui(widgetui, folder, units, techs, tree, names, resources):
    """HUD picture rebuilt from widgetui (Town Center selected as the example), its boxes and panel textures."""
    from PIL import Image

    folder.mkdir(parents=True, exist_ok=True)
    overlays = _command_overlays(units, techs, tree, widgetui, TOWN_CENTER)
    town_center = units[TOWN_CENTER]
    icon = _icon(widgetui, "buildings", town_center.icon_id)
    if icon:
        overlays["CommandPanel/BackgroundRight/Clipped/ObjectImage"] = Image.open(icon)
    texts = {
        "CommandPanel/BackgroundRight/Clipped/ObjectName": names.get(TOWN_CENTER, "Town Center"),
        "CommandPanel/BackgroundRight/Clipped/ObjectHealth": f"{town_center.hit_points}/{town_center.hit_points}",
        "CommandPanel/BackgroundRight/Clipped/ObjectOwnerNameCulture": "Player 1 (Britons)",
    }
    fonts = sorted((resources / "_common" / "fonts").glob("centrg_.ttf"))
    image, boxes = compose_hud(widgetui, overlays=overlays, texts=texts, font=fonts[0] if fonts else None)
    image.save(folder / "hud.png")
    others = {}
    for panel in ["notificationpanel", "objectivespanel", "GameNotificationPanel"]:
        path = widgetui / (panel + ".json")
        if path.is_file():
            others.update(layout(_read_json(path)))
    (folder / "layout.json").write_text(json.dumps({"screen": list(SCREEN), "boxes": {**boxes, **others}}, indent=1) + "\n",
                                        encoding="utf-8")
    panels = widgetui / "textures" / "ingame" / "panels" / "WEST"
    for name in ["resource-panel", "menu-panel", "command-panel_collapsed", "single-selection-panel", "map-panel"]:
        if (panels / (name + ".png")).is_file():
            Image.open(panels / (name + ".png")).save(folder / (name.replace("_", "-") + ".png"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--install", type=Path, default=DEFAULT_INSTALL)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--no-art", action="store_true", help="skip icons and the HUD picture")
    args = parser.parse_args(argv)
    if args.out.resolve().is_relative_to(args.install.resolve()):
        parser.error("--out must be outside the game install")
    manifest = extract(args.install, args.out, art=not args.no_art)
    print(json.dumps(manifest["counts"]))


if __name__ == "__main__":
    main()
