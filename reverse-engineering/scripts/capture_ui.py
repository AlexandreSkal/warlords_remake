#!/usr/bin/env python3
"""Collect the WBC2 user interface reference for the Hub (Reference: WBC2 > UI).

    capture_ui.py play SEQUENCE           # drive a running play_wbc2.py session
    capture_ui.py collect <extracted_dir>  # build <extracted_dir>/ui/

`play` runs one of SEQUENCES below through play_wbc2 (start the game first with
`play_wbc2.py start`). Screens that need a building or units on a random map
were reached by hand with `play_wbc2.py do`; notes/wbc2-ui.md lists the steps.

`collect` writes, from files that are already extracted:
  ui/<screen>.png        screenshots copied from play/shots/<screen>.png
  ui/<detail>.png        crops of a screenshot (minimap, message bar)
  ui/sprites/<name>.png  interface bitmaps from xcr/GlobalPict, magenta keyed
  ui/hotkeys.json        the manual's hot key tables (Hot_Keys.htm)
Everything stays under extracted/ (ignored by git). Missing inputs are listed
and skipped.
"""
import json
import re
import shutil
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image

# Screenshots in play/shots/, 1024x768 (the menus use the top-left 800x600).
SCREENS = ("main-menu", "skirmish-setup", "hud-hero", "hud-hero-attributes", "hud-group",
           "hud-building", "hud-production-queue", "build-dialog", "production-dialog", "game-menu")
# Details cut out of a screenshot: name -> (source shot, (x, y, width, height)).
CROPS = {
    "minimap": ("hud-hero", (132, 624, 128, 128)),
    "message-bar": ("hud-message", (184, 4, 498, 41)),
}
SPRITES = ("ControlPanel_1024", "SpellPopup", "SpellButtons1", "SphereButtons", "SSPSpellSpheres",
           "ProductionSlots", "MyStatusBar", "Buttons_ControlPanel", "MMBackground")
MAGENTA = (255, 0, 255)

# Main menu buttons (800x600 window) and the fixed in-match keys.
MENU_BUTTONS = {"campaign": (100, 190), "skirmish": (96, 366), "multiplayer": (215, 515), "exit": (400, 560),
                "tutorial": (590, 515), "editor": (700, 370), "options": (705, 190)}
SEQUENCES = {
    "menu": [word for name, (x, y) in MENU_BUTTONS.items()
             for word in ("move", str(x - 5), str(y - 5), "wait", "0.5", "move", str(x), str(y),
                          "wait", "1.5", "shot", f"menu-{name}")],
    "hud": ("key ctrl+h wait 1.5 shot hud-hero "
            "move 345 690 wait 0.5 rclick 345 690 wait 2 shot hud-hero-attributes rclick 345 690 wait 1 "
            "key b wait 1.5 shot build-dialog key Escape wait 1 "
            "key alt+g wait 2 shot game-menu key Escape wait 1").split(),
}


class _Cells(HTMLParser):
    """Text of every table cell, grouped by row."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.cell = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag == "td":
            self.cell = []

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None and self.rows:
            self.rows[-1].append(re.sub(r"\s+", " ", unescape("".join(self.cell))).strip())
            self.cell = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def parse_hotkeys(html):
    """Sections of {action, key} rows; a row whose key cell reads KEY starts a section."""
    parser = _Cells()
    parser.feed(html)
    sections = []
    for cells in parser.rows:
        if len(cells) != 2:
            continue
        action, key = (cell.replace("\xa0", " ").strip() for cell in cells)
        if key == "KEY":
            sections.append({"section": action.capitalize(), "rows": []})
        elif sections and action and key:
            sections[-1]["rows"].append({"action": action, "key": re.sub(r"\s+-", "-", key)})
    return sections


def keyed(image):
    rgba = image.convert("RGBA")
    rgba.putdata([(0, 0, 0, 0) if pixel[:3] == MAGENTA else pixel for pixel in rgba.get_flattened_data()])
    return rgba


def collect(extracted):
    extracted = Path(extracted)
    shots, out = extracted / "play" / "shots", extracted / "ui"
    (out / "sprites").mkdir(parents=True, exist_ok=True)
    written, missing = [], []
    for screen in SCREENS:
        source = shots / f"{screen}.png"
        if source.is_file():
            shutil.copyfile(source, out / source.name)
            written.append(source.name)
        else:
            missing.append(str(source.relative_to(extracted)))
    for name, (screen, (x, y, width, height)) in CROPS.items():
        source = shots / f"{screen}.png"
        if source.is_file():
            Image.open(source).convert("RGB").crop((x, y, x + width, y + height)).save(out / f"{name}.png")
            written.append(f"{name}.png")
        else:
            missing.append(str(source.relative_to(extracted)))
    for name in SPRITES:
        source = extracted / "xcr" / "GlobalPict" / f"{name}.bmp"
        if source.is_file():
            keyed(Image.open(source)).save(out / "sprites" / f"{name}.png")
            written.append(f"sprites/{name}.png")
        else:
            missing.append(str(source.relative_to(extracted)))
    manual = extracted / "manuals" / "Battlecry_II_Appendix" / "Hot_Keys.htm"
    if manual.is_file():
        hotkeys = parse_hotkeys(manual.read_text(encoding="latin-1"))
        (out / "hotkeys.json").write_text(json.dumps(hotkeys, indent=1), encoding="utf-8")
        written.append("hotkeys.json")
    else:
        missing.append(str(manual.relative_to(extracted)))
    return written, missing


def play(sequence):
    sys.path.insert(0, str(Path(__file__).parent))
    import play_wbc2
    if sequence not in SEQUENCES:
        raise ValueError(f"Unknown sequence {sequence}; use one of {', '.join(SEQUENCES)}")
    steps = play_wbc2.parse(SEQUENCES[sequence])
    screen = play_wbc2.Screen()
    for action, values in steps:
        getattr(screen, action)(*values)


def main(args):
    if len(args) == 2 and args[0] == "collect":
        written, missing = collect(args[1])
        print(f"wrote {len(written)} files to {Path(args[1]) / 'ui'}")
        for path in missing:
            print(f"missing {path}")
    elif len(args) == 2 and args[0] == "play":
        play(args[1])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (RuntimeError, ValueError) as error:
        raise SystemExit(f"capture_ui: {error}")
