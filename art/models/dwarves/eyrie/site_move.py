"""The movement of going_up.py (level 1) and upgrades.py (levels 2 and 3) as shader code for Unreal (T467): export_eyrie.py
writes it into building.json and import_building.py puts it into the material of the work. Checked by verify_site_move.py.

As ../citadel-wbc2/site_move.py, but the crane follows the list of places of work.Hook. What is rolled, pushed or carried by
hand goes in hops of copies with straight paths, so only wheel, jib and load have a movement of their own."""
import importlib.util
import math
from pathlib import Path

import work

spec = importlib.util.spec_from_file_location("tower_site_move", Path(__file__).resolve().parent.parent / "tower-dwarf/site_move.py")
tower = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower)
num = tower.num


def crane(level):
    if level == 1:
        import going_up
        return going_up.hook()
    import upgrades
    return {2: upgrades.two_hook, 3: upgrades.three_hook}[level]()


def code(level=1):
    H = crane(level)
    C = work.r.Crane  # where the crane stands: crane() has just set it
    vec = lambda v: "float3(" + ", ".join(num(x) for x in v) + ")"  # noqa: E731
    wheel, jib, load = (work.KINDS[k] for k in ("wheel", "jib", "load"))
    n = len(H.keys)
    keys = ", ".join(vec((t, math.radians(deg), lift)) for t, deg, lift in H.keys)
    return f"""
#define EASE(x) (saturate(x) * saturate(x) * (3.0 - 2.0 * saturate(x)))
if (P < Hours.x || P >= Hours.y) return GONE;
int k = int(round(Kind));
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
    B = m + float3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z + (k == {load} ? lift - {num(C.LOAD)} : {num(H.raised)}));
  }}
}}"""


if __name__ == "__main__":
    print(code())
