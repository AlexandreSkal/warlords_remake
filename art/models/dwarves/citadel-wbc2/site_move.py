"""The movement of going_up.py (level 1) and upgrades.py (levels 2 to 5) as shader code for Unreal (T419, T436): export_citadel_wbc2.py writes it into
building.json and import_building.py puts it into the material of the building site. Checked by verify_site_move.py.

As ../tower-dwarf/site_move.py, whose helpers it uses: given P, A, Hours, Path, More and Kind it leaves the moved corner in B,
or returns GONE. Shutters climb by copies here, so only wheel, jib and load have a movement of their own: raising.Crane.at()."""
import importlib.util
from pathlib import Path

import going_up as up
import raising

spec = importlib.util.spec_from_file_location("tower_site_move", Path(__file__).resolve().parent.parent / "tower-dwarf/site_move.py")
tower = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tower)
num, ramps, ease = tower.num, tower.ramps, tower.ease


def crane(level):
    if level == 1:
        return up.crane()
    import upgrades
    return upgrades.crane(level)


def code(level=1, C=None):
    """C: the crane of another building that goes up by the rules of raising.py, as the Foundry."""
    C = C or crane(level)
    vec = lambda v: "float3(" + ", ".join(num(x) for x in v) + ")"  # noqa: E731
    row = lambda v: "{" + ", ".join(num(x) for x in v) + "}"  # noqa: E731
    wheel, jib, load = (raising.KINDS[k] for k in ("wheel", "jib", "load"))
    over = [max(a + .5, b) for a, b in zip(C.put, C.over)]
    t = C.parts
    there, back = ease('c', t[1], t[2]), ease('c', t[5], t[6])
    aim = f" + {num(C.aim)} * ({there} - {back})" if C.aim else ""  # where the jib sets down
    grown = "0.0"  # the mast grows for a while
    if C.grow:
        a, da, b, db = C.grow
        grown = f"{num(C.raised)} * ({ease('P', a, a + da)} - {ease('P', b, b + db)})"
    return f"""
#define EASE(x) (saturate(x) * saturate(x) * (3.0 - 2.0 * saturate(x)))
if (P < Hours.x || P >= Hours.y) return GONE;
int k = int(round(Kind));
float far = 1.0 - EASE((P - Hours.x) / abs(More.y));
if (More.y > 0.0 && Hours.y < 1.5) far = max(far, EASE((P - Hours.y + More.y) / More.y));
float3 B = A + float3(Path.x, Path.y, More.x) * far;
if (k >= {wheel} && k <= {load}) {{
  const float puts[{C.count}] = {row(C.put)};
  const float overs[{C.count}] = {row(over)};
  float n = (min(max(P, {num(C.first)}), {num(C.last)} - 0.000001) - {num(C.first)}) / {num(C.cycle)}, c = frac(n);
  float put = puts[int(n)], over = overs[int(n)];
  float lift = over * {ramps('c', t[:2], (0, 1))} + (put - over) * {ramps('c', (t[2], t[3], t[4], t[5]), (0, 1, 1, 0))} - over * {ramps('c', t[6:], (0, 1))};
  if (k == {wheel}) {{
    float a = {num(C.SPIN)} * (lift - {num(C.LOAD)});
    float3 w = {vec(C.WHEEL)}, d = B - w;
    B = w + float3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));
  }} else {{
    float a = {num(C.pick)} * (1.0 - {there} + {back}){aim};
    float3 m = {vec(C.BASE)}, d = B - m;
    B = m + float3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z + (k == {load} ? lift - {num(C.LOAD)} : {grown}));
  }}
}}"""


if __name__ == "__main__":
    print(code())
