#!/usr/bin/env python3
"""Build one WBC2 reference sheet per balance unit, the input for concept art (T135).

Usage: build_reference_sheets.py <extracted_dir> <content/balance/units> [out_dir]
Writes <out_dir>/<race>/<id>.png (portrait, game frames, facts),
<out_dir>/<race>/<id>-portrait.png (clean portrait on white, the image to
attach as a reference) and <out_dir>/index.json. Default out_dir:
<extracted_dir>/reference-sheets. Output is WBC2 art: keep it outside git.
"""
import json
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from rle_sprite import decode  # noqa: E402

BUTTONS_TOP = 144  # interface sheets: portrait above this row, buttons below
DIRECTIONS = 8
SIZE = (1500, 900)
FONT = "/usr/share/fonts/TTF/DejaVuSans.ttf"


def portrait(sheet: Image.Image):
    """The portrait of an interface sheet, without buttons or stray pixel rows."""
    block = sheet.crop((0, 0, sheet.width, min(BUTTONS_TOP, sheet.height)))
    alpha = block.getchannel("A")
    bands, start = [], None
    for y in range(block.height + 1):
        filled = y < block.height and alpha.crop((0, y, block.width, y + 1)).getbbox()
        if filled and start is None:
            start = y
        elif not filled and start is not None:
            bands.append((start, y))
            start = None
    if not bands:
        return None
    top, bottom = max(bands, key=lambda band: band[1] - band[0])
    block = block.crop((0, top, block.width, bottom))
    return block.crop(block.getbbox())


def solid(image: Image.Image) -> Image.Image:
    """Mask of the opaque pixels: the unit without its shadow."""
    return image.getchannel("A").point(lambda a: 255 if a == 255 else 0)


def column_count(mask: Image.Image, row_height: int) -> int:
    """Most columns whose borders cut (almost) no sprite."""
    def filled(x):
        return mask.crop((x, 0, x + 1, mask.height)).histogram()[255]

    best = 1
    for count in range(2, mask.width // 24 + 1):
        if mask.width % count:
            continue
        cell = mask.width // count
        if cell < row_height * 0.6:
            break
        cut = sum(min(filled(c * cell - 1), filled(c * cell)) for c in range(1, count))
        if cut <= 0.01 * mask.height * (count - 1):
            best = count
    return best


def first_frames(sheet: Image.Image) -> list:
    """First frame of each of the 8 directions of an animation sheet."""
    height = sheet.height // DIRECTIONS
    mask = solid(sheet)
    width = sheet.width // column_count(mask, height)
    frames = []
    for row in range(DIRECTIONS):
        box = (0, row * height, width, (row + 1) * height)
        bounds = mask.crop(box).getbbox()
        if bounds:
            frames.append(sheet.crop(box).crop(bounds))
    return frames


def load(files: dict, code: str, suffixes) -> Image.Image | None:
    for suffix in suffixes:
        path = files.get((code + suffix).lower())
        if path and path.read_bytes()[:2] in (b"RL", b"RS"):
            return decode(path.read_bytes())
    return None


def fit(image: Image.Image, width: int, height: int, resample) -> Image.Image:
    scale = min(width / image.width, height / image.height)
    return image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), resample)


def font(size: int):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default(size)


def facts(unit: dict, reference: dict) -> list[str]:
    lines = [f"{unit['race']} · {', '.join(unit.get('tags', [])) or 'no tag'} · {unit.get('damageType', 'no')} damage · {unit['reference']}"]
    for race, row in (reference.get("manual_by_race") or {}).items():
        special = (row or {}).get("special")
        if special:
            lines.append(f"{race}: {special}")
    return lines + ([unit["notes"]] if unit.get("notes") else [])


def draw_sheet(unit: dict, reference: dict, face, frames: list) -> Image.Image:
    sheet = Image.new("RGB", SIZE, "white")
    draw = ImageDraw.Draw(sheet)
    draw.text((30, 20), unit["name"], fill="black", font=font(38))
    if face:
        big = fit(face, 640, 640, Image.Resampling.LANCZOS)
        sheet.paste(big, (30, 90), big)
    else:
        draw.text((30, 90), "NO PORTRAIT", fill="red", font=font(28))
    scale = min([6] + [185 / f.width for f in frames] + [290 / f.height for f in frames])
    for index, frame in enumerate(frames):
        view = frame.resize((round(frame.width * scale), round(frame.height * scale)), Image.Resampling.NEAREST)
        sheet.paste(view, (700 + index % 4 * 195, 90 + index // 4 * 310), view)
    if not frames:
        draw.text((700, 90), "NO GAME FRAMES", fill="red", font=font(28))
    text = "\n".join(line for fact in facts(unit, reference) for line in textwrap.wrap(fact, 130))
    draw.text((30, 750), text, fill="black", font=font(18))
    return sheet


def build(units: list, references: dict, picts: Path, out: Path) -> list:
    files = {p.stem.lower(): p for p in sorted(picts.iterdir())}
    index = []
    for unit in units:
        code = unit["reference"]
        interface = load(files, code, ["i"])
        face = portrait(interface) if interface else None
        action = load(files, code, ["w", ""])
        frames = first_frames(action) if action else []
        folder = out / unit["race"]
        folder.mkdir(parents=True, exist_ok=True)
        draw_sheet(unit, references.get(code, {}), face, frames).save(folder / f"{unit['id']}.png")
        if face:
            big = fit(face, 900, 900, Image.Resampling.LANCZOS)
            clean = Image.new("RGB", (1024, 1024), "white")
            clean.paste(big, ((1024 - big.width) // 2, (1024 - big.height) // 2), big)
            clean.save(folder / f"{unit['id']}-portrait.png")
        index.append({
            "id": unit["id"], "race": unit["race"], "code": code,
            "sheet": f"{unit['race']}/{unit['id']}.png",
            "portrait": f"{unit['race']}/{unit['id']}-portrait.png" if face else None,
            "frames": len(frames),
            "missing": [name for name, value in (("portrait", face), ("frames", frames)) if not value],
        })
    (out / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    return index


def main() -> None:
    root, balance = Path(sys.argv[1]), Path(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else root / "reference-sheets"
    units = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(balance.glob("*.json"))]
    references = {row["code"]: row for row in json.loads((root / "units-merged.json").read_text(encoding="utf-8"))}
    index = build(units, references, root / "xcr" / "GamePicts", out)
    print(f"{len(index)} sheets in {out}")
    for row in index:
        if row["missing"]:
            print(f"  {row['id']} ({row['code']}): no {' or '.join(row['missing'])}")


if __name__ == "__main__":
    main()
