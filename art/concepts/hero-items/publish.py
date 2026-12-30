#!/usr/bin/env python3
"""Put the drawings of items.tsv into content/heroes/items/<id>/ as item.json and picture.jpg.

Usage: publish.py <folder of the drawings>     (rewrites both files of every item that has a drawing)
"""
import csv
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ITEMS = HERE.parents[2] / "content" / "heroes" / "items"
SETS = {"sirian": "Treasure of Sirian", "flame": "Treasure of Fire", "ice": "Treasure of Ice",
        "serpent": "Serpentine Treasure", "dwarven": "Dwarven Treasure", "elven": "Elven Treasure",
        "vampiric": "Vampire's Treasure", "elcor": "Elcor's Treasure"}


def main() -> None:
    drawings, missing = Path(sys.argv[1]), []
    with open(HERE / "items.tsv", encoding="utf-8") as file:
        rows = list(csv.reader(file, delimiter="\t", quoting=csv.QUOTE_NONE))
    for item_id, slot, name, kind, group, origin, description in rows:
        drawing = drawings / f"{item_id}.png"
        if not drawing.exists():
            missing.append(item_id)
            continue
        folder = ITEMS / item_id
        folder.mkdir(parents=True, exist_ok=True)
        record = {"name": name, "draft": True, "slot": slot, "kind": kind,
                  **({"set": SETS[group]} if group else {}), "origin": origin, "description": description}
        (folder / "item.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        Image.open(drawing).convert("RGB").resize((1024, 1024), Image.LANCZOS).save(folder / "picture.jpg", quality=90)
    print(f"{len(rows) - len(missing)} items published" + (f", without a drawing: {' '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
