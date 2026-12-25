"""The movement of going_up.py as shader code for Unreal (T402): export_armory.py writes it into building.json and
import_building.py puts it into the material of the building site. Checked by verify_site_move.py.

As ../tower-dwarf/site_move.py, whose helpers it uses: given P, A, Hours, Path, More and Kind it leaves the moved corner in B,
or returns GONE. Moulds and shutters climb by copies here, so only wheel, jib and load (1, 2, 3) have a movement of their own."""
import importlib.util
from pathlib import Path

import going_up as up

spec = importlib.util.spec_from_file_location("tower_site_move", Path(__file__).resolve().parent.parent / "tower-dwarf/site_move.py")
tower = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower)
num, ramps, ease = tower.num, tower.ramps, tower.ease


def code():
    vec = lambda v: "float3(" + ", ".join(num(x) for x in v) + ")"  # noqa: E731
    first, last = up.CRANE
    wheel, jib, load = (up.KINDS[k] for k in ("wheel", "jib", "load"))
    return f"""
#define EASE(x) (saturate(x) * saturate(x) * (3.0 - 2.0 * saturate(x)))
if (P < Hours.x || P >= Hours.y) return GONE;
int k = int(round(Kind));
float far = 1.0 - EASE((P - Hours.x) / abs(More.y));
if (More.y > 0.0 && Hours.y < 1.5) far = max(far, EASE((P - Hours.y + More.y) / More.y));
float3 B = A + float3(Path.x, Path.y, More.x) * far;
if (k >= {wheel} && k <= {load}) {{
  float q = min(max(P, {num(first)}), {num(last)} - 0.000001);
  float n = (q - {num(first)}) / {num(up.CYCLE)}, c = frac(n);
  float put = {ramps('q', (.17, .30, .43, .56, .69, .82), (2.0, up.LOAD, 5.2, up.LOAD_2, 8.9, 9.5))};
  float over = max(put + 0.5, n < 2.0 ? 3.3 : n < 3.0 ? 6.4 : n < 4.0 ? 0.0 : 10.2);
  float lift = c < 0.36 ? over * saturate((c - 0.02) / 0.34) : c < 0.67 ? lerp(over, put, saturate((c - 0.48) / 0.07)) : c < 0.81 ? lerp(put, over, saturate((c - 0.67) / 0.04)) : over * saturate((1.0 - c) / 0.19);
  if (k == {wheel}) {{
    float a = {num(up.SPIN)} * (lift - {num(up.LOAD)});
    float3 w = {vec(up.WHEEL)}, d = B - w;
    B = w + float3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));
  }} else {{
    float a = {num(up.PICK)} * (1.0 - {ease('c', .36, .48)} + {ease('c', .71, .82)});
    float high = k == {load} ? lift - {num(up.LOAD)} : {num(up.RAISE)} * ({ease('P', .574, .600)} - {ease('P', .872, .892)});
    float3 m = {vec(up.BASE)}, d = B - m;
    B = m + float3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z + high);
  }}
}}"""


if __name__ == "__main__":
    print(code())
