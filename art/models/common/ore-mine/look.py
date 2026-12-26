"""Pictures of an Ore Mine model with the cameras, light and meadow of its approved views (T360).

    blender -b --factory-startup --python-exit-code 1 -P look.py -- <model.glb> <out dir> <views> <1|2|3> [scale 0..1] [dwarf.glb] [samples] [level-2|level-3] [fire]

views: those of character.py (front, high, back, side-front, side-left, side-back, side-right, game) and the close-ups
gate, vat, tub, tubes and top. The second half of character.py makes the picture; the mine itself is the model.
level-2, level-3: the cameras of build_level.py (T395, T446). fire: the flames of the concept, which the game will make as an effect.
"""
import sys
from pathlib import Path

import bpy

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
CONCEPT = ROOT / "art/concepts/common/ore-mine"
GLB, OUT, VIEWS, STAGE, *rest = sys.argv[sys.argv.index("--") + 1:]
LEVEL, FIRE = next((n for n in (2, 3) if f"level-{n}" in rest), 0), "fire" in rest
rest = [r for r in rest if r not in ("level-2", "level-3", "fire")]
Q, DWARF, SAMPLES = (rest + ["1", "-", "28"][len(rest):])[:3]
CLOSE = {"gate": (30, 25, (0, -3, 1.2), 5.5), "vat": (38, 215, (0, 3.2, 2.2), 6.5), "tub": (38, 75, (2.4, 3.6, .8), 5), "tubes": (30, 80, (3, 0, .8), 4.5), "top": (38, 45, (0, 0, 3), 5.5)}
if LEVEL:
    CLOSE = {"gate": (30, 25, (0, -3.6, 1.0), 7.5), "hoods": (38, 135, (.2, 4.4, 2.0), 7.5), "tub": (30, 75, (2.6, 3.8, 1.6), 5.5), "bench": (38, 60, (3.8, 2.0, .6), 5), "top": (45, 45, (0, 0, 4.6), 3.6),
             "left": (30, 215, (-2.2, 4.4, 1.8), 6)}
sys.argv = ["character.py", "--", *([str(LEVEL)] if LEVEL else []), VIEWS, OUT, Q, DWARF, STAGE, SAMPLES]
text = (CONCEPT / "character.py").read_text()
head, rest = text.split("pyramid(), cap(), gate()")
tail = "# ---------------------------------------------------------------- the field" + rest.split("# ---------------------------------------------------------------- the field")[1]
if LEVEL:
    level = (CONCEPT / "build_level.py").read_text()
    head, rest = level.split("pyramid(), chimney(), gate()")
    swaps = []
    exec(compile(rest[rest.index('run("mine = [o for o"'):], "build_level.py", "exec"), {"run": lambda start, end, swap: swaps.extend(swap)})
    for old, new in swaps:
        assert old in tail, old
        tail = tail.replace(old, new)
a, b = tail.split('for view in VIEWS.split(","):')
names = {"__name__": "mine", "__file__": str(CONCEPT / "build_level.py")}
exec(compile(head, "character.py", "exec"), names)
bpy.ops.import_scene.gltf(filepath=GLB)
if FIRE:  # sizes of chimney() and hood() in build_level.py
    names["flames"]("chimney-fire", 0, 0, names["CAP"] + .08, .46, 1.35, 6)
    for x in (2.55, -2.55):
        names["flames"]("hood-fire", x, 5.55, names["S"]["hood"] - .85, names["S"]["mouth"] * .72, 1.45, 5)
        names["flames"]("tub-fire", x, 5.55, 1.06, .55, .75, 5)
print("TRIANGLES", sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons))
exec(compile(a, "character.py", "exec"), names)
near = [v for v in VIEWS.split(",") if v in CLOSE]
names["VIEWS"] = ",".join(v for v in VIEWS.split(",") if v not in CLOSE)
if near:
    names["scene"].render.film_transparent = True
    names["bg"].inputs["Strength"].default_value, names["sun"].energy, names["sun"].angle = .62, 2.9, .35
    for v in near:
        pitch, turn, at, wide = CLOSE[v]
        names["cam"].type, names["cam"].ortho_scale = "ORTHO", wide
        names["shot"](v, pitch, turn, at, 40, (1100, 900))
if names["VIEWS"]:
    exec(compile('for view in VIEWS.split(","):' + b, "character.py", "exec"), names)
