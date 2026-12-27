"""The movement of going_up.py as shader code for Unreal (T489): export_mortar.py writes it into building.json and
import_building.py puts it into the material of the building site. Checked by verify_site_move.py.

As ../eyrie/site_move.py: the crane follows a list of places, here ROWS of going_up.py. Its mast may grow for a while, as that
of the College, which uses this file too. Sled, lid and hoses go in hops of
copies with straight paths, so only wheel, jib and load have a movement of their own."""
import importlib.util
from pathlib import Path

import going_up as up

spec = importlib.util.spec_from_file_location("tower_site_move", Path(__file__).resolve().parent.parent / "tower-dwarf/site_move.py")
tower = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower)
num = tower.num
HUNG = 8  # the kind of a blue sheet that hangs in the crane: a load that takes the colour of the side


def code():
    C = up.CRANE
    vec = lambda v: "float3(" + ", ".join(num(x) for x in v) + ")"  # noqa: E731
    wheel, jib, load = (up.KINDS[k] for k in ("wheel", "jib", "load"))
    n = len(C.t)
    grown = "0.0"
    if C.grow:
        a, da, b, db = C.grow
        grown = f"{num(C.raised)} * ({tower.ease('P', a, a + da)} - {tower.ease('P', b, b + db)})"
    keys = ", ".join(vec(row) for row in zip(C.t, C.a, C.h))
    return f"""
#define EASE(x) (saturate(x) * saturate(x) * (3.0 - 2.0 * saturate(x)))
if (P < Hours.x || P >= Hours.y) return GONE;
int k = int(round(Kind));
if (k == {HUNG}) k = {load};
float far = 1.0 - EASE((P - Hours.x) / abs(More.y));
if (More.y > 0.0 && Hours.y < 1.5) far = max(far, EASE((P - Hours.y + More.y) / More.y));
float3 B = A + float3(Path.x, Path.y, More.x) * far;
if (k >= {wheel} && k <= {load}) {{
  const float3 keys[{n}] = {{{keys}}};
  int i = 0;
  while (i < {n - 2} && P >= keys[i + 1].x) i++;
  float u = EASE((P - keys[i].x) / (keys[i + 1].x - keys[i].x));
  float a = keys[i].y + (keys[i + 1].y - keys[i].y) * u, lift = keys[i].z + (keys[i + 1].z - keys[i].z) * u;
  if (k == {wheel}) {{
    a = {num(C.SPIN)} * (lift - {num(C.LOAD)});
    float3 w = {vec(C.WHEEL)}, d = B - w;
    B = w + float3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));
  }} else {{
    float3 m = {vec(C.BASE)}, d = B - m;
    B = m + float3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z + (k == {load} ? lift - {num(C.LOAD)} : {grown}));
  }}
}}"""


if __name__ == "__main__":
    print(code())
