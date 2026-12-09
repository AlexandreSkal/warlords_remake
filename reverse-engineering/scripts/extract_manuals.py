#!/usr/bin/env python3
"""Extract WBC2 CHM manuals into plain text and structured unit data.

Usage: extract_manuals.py <game_dir> <out_dir>

Steps:
1. Unpack every Documentation/*.chm with 7z into <out_dir>/manuals/<name>/.
2. Convert every manual page to text in <out_dir>/manuals-text/<name>/<page>.txt.
3. Parse the per-race unit tables into <out_dir>/units.json.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ARMOR_ROWS = ["Piercing", "Slashing", "Crushing", "Fire", "Magic"]
SKIP_PAGES = {"Contents"}


def clean(fragment: str) -> str:
    text = re.sub(r"(?i)<br\s*/?>", " ", fragment)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()


def page_text(raw: str) -> str:
    text = re.sub(r"(?is)<(script|style|head).*?</\1>", "", raw)
    text = re.sub(r"(?i)</t[dh]>", " | ", text)
    text = re.sub(r"(?i)</(tr|p|h\d|li|div)>|<br\s*/?>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip(" |") for line in text.splitlines()]
    return "\n".join(line for line in lines if line) + "\n"


def table_rows(raw: str):
    for row in re.findall(r"(?is)<tr.*?</tr>", raw):
        yield [clean(c) for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", row)]


def parse_cost(value: str) -> dict:
    """'150G + 150M' -> {'G': 150, 'M': 150}. Resource letters kept as-is."""
    cost = {}
    for amount, res in re.findall(r"(\d+)\s*([A-Z])", value):
        cost[res] = int(amount)
    return cost


def parse_race_page(name: str, raw: str) -> dict:
    rows = list(table_rows(raw))
    header = next((r for r in rows if r and r[0] == "" and len(r) > 2), None)
    if header is None:
        return {}
    units = [{"name": n} for n in header[1:]]
    width = len(header)
    for row in rows:
        if len(row) == width and row[0]:
            key = row[0]
            for unit, value in zip(units, row[1:]):
                if key in ARMOR_ROWS:
                    unit.setdefault("armor", {})[key.lower()] = value
                else:
                    unit[key] = value
        elif len(row) == 2 and row[0] in {u["name"] for u in units}:
            unit = next(u for u in units if u["name"] == row[0])
            unit["special"] = "" if row[1] == "-" else row[1]
    for unit in units:
        if "Cost" in unit:
            unit["cost_parsed"] = parse_cost(unit["Cost"])
    intro = page_text(raw).split("\n")
    return {"race": name.replace("_", " "), "notes": " ".join(intro[1:4]), "units": units}


def main() -> None:
    game_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    manuals, texts = out_dir / "manuals", out_dir / "manuals-text"
    races = []
    for chm in sorted((game_dir / "Documentation").glob("*.chm")):
        name = chm.stem.replace(" ", "_")
        dest = manuals / name
        subprocess.run(["7z", "x", "-y", f"-o{dest}", str(chm)], check=True,
                       stdout=subprocess.DEVNULL)
        for page in sorted(dest.glob("*.htm")):
            raw = page.read_text(encoding="latin-1")
            (texts / name).mkdir(parents=True, exist_ok=True)
            (texts / name / f"{page.stem}.txt").write_text(page_text(raw), encoding="utf-8")
            if name.endswith("Units") and page.stem not in SKIP_PAGES:
                race = parse_race_page(page.stem, raw)
                if race:
                    races.append(race)
    (out_dir / "units.json").write_text(json.dumps(races, indent=2), encoding="utf-8")
    print(f"{len(races)} unit pages, {sum(len(r['units']) for r in races)} units")


if __name__ == "__main__":
    main()
