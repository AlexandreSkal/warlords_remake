"""The movement of going_up.py as shader code for Unreal (T380): export_tower.py writes it into building.json and
import_building.py puts it into the material of the building site. Checked by verify_site_move.py.

It works in metres of the art. Given: P (progress), A (the corner at its place), Hours (start, end), Path (x, y),
More (z of the path, duration: negative when the piece does not leave the way it came), Kind (going_up.KINDS).
Leaves the moved corner in B, or returns GONE when the piece is not there."""
import math

import going_up as up


def num(v):
    return f"{float(v):.7g}" if "." in f"{float(v):.7g}" or "e" in f"{float(v):.7g}" else f"{float(v):.7g}.0"


def ramps(x, xs, ys):
    """np.interp as one sum."""
    parts = [f"{num(b - a)} * saturate(({x} - {num(p)}) / {num(q - p)})" for p, q, a, b in zip(xs, xs[1:], ys, ys[1:]) if a != b]
    return f"({num(ys[0])} + {' + '.join(parts)})"


def ease(x, a, b):
    return f"EASE(({x} - {num(a)}) / {num(b - a)})"


def shutter_moves():
    """(from, to, height, turn before) of every climb of the shutters; as going_up.shutters."""
    out = []
    for s, (t0, t1, n) in enumerate(up.SPANS):
        dt, step = (t1 - t0) / n, .34 if s == 0 else (up.CUT[s + 1] - up.CUT[s]) / n
        for k in range(n if s < 2 else n - 1):
            top = up.CUT[1] - step * (n - 1 - k) if s == 0 else up.CUT[s] + step * (k + 1)
            out.append((t0 + dt * (k + .44), t0 + dt * (k + .96), max(top, .45)))
    return [(*m, 28 if (i - up.SPANS[0][2]) % 2 else 0) for i, m in enumerate(out)]


def code():
    moves, vec = shutter_moves(), lambda v: "float3(" + ", ".join(num(x) for x in v) + ")"
    radius = lambda z: ramps(z, (-.15, 1.54, 2.0, 5.84, 6.2, 9.64), (2.10, 2.0856, 2.055, 1.9285, 1.878, 1.68))
    first, last = up.CRANE
    return f"""
#define EASE(x) (saturate(x) * saturate(x) * (3.0 - 2.0 * saturate(x)))
if (P < Hours.x || P >= Hours.y) return GONE;
int k = int(round(Kind));
float far = 1.0 - EASE((P - Hours.x) / abs(More.y));
if (More.y > 0.0 && Hours.y < 1.5) far = max(far, EASE((P - Hours.y + More.y) / More.y));
float3 B = A + float3(Path.x, Path.y, More.x) * far;
if (k == 1 || k == 2) {{
  const float4 climbs[{len(moves)}] = {{{', '.join('float4(' + ', '.join(num(v) for v in m) + ')' for m in moves)}}};
  float z = 0.45, a = 0.0;
  for (int i = 0; i < {len(moves)}; i++) if (P > climbs[i].x) {{
    float u = EASE((P - climbs[i].x) / (climbs[i].y - climbs[i].x));
    z += (climbs[i].z - z) * u;
    a = climbs[i].w + (28.0 - 2.0 * climbs[i].w) * u;
  }}
  float home = k == 1 ? {num(up.FORM_HOME[1])} : {num(up.FORM_HOME[2])};
  float wide = {radius('z')} / (k == 1 ? {num(up.radius(up.FORM_HOME[1]))} : {num(up.radius(up.FORM_HOME[2]))});
  a *= {num(math.pi / 180)};
  B = float3((B.x * cos(a) - B.y * sin(a)) * wide, (B.x * sin(a) + B.y * cos(a)) * wide, B.z + z - home);
}}
if (k >= 3 && k <= 5) {{
  float q = min(max(P, {num(first)}), {num(last)} - 0.000001);
  float n = (q - {num(first)}) / {num(up.CYCLE)}, c = frac(n);
  float put = {ramps('q', (first, .17, .30, .43, .56, .69, .82), (1.1, 1.3, up.LOAD, 4.5, 6.35, 8.9, 11.1))};
  float over = max(put + 0.5, n < 2.0 ? 0.0 : n < 4.0 ? 6.5 : 11.3);
  float lift = c < 0.36 ? over * saturate((c - 0.02) / 0.34) : c < 0.67 ? lerp(over, put, saturate((c - 0.48) / 0.07)) : c < 0.81 ? lerp(put, over, saturate((c - 0.67) / 0.04)) : over * saturate((1.0 - c) / 0.19);
  if (k == 3) {{
    float a = {num(up.SPIN)} * (lift - {num(up.LOAD)});
    float3 w = {vec(up.WHEEL)}, d = B - w;
    B = w + float3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));
  }} else {{
    float a = {num(up.PICK)} * (1.0 - {ease('c', .36, .48)} + {ease('c', .71, .82)});
    float high = k == 5 ? lift - {num(up.LOAD)} : {num(up.RAISE)} * ({ease('P', .574, .600)} - {ease('P', .872, .892)});
    float3 m = {vec(up.BASE)}, d = B - m;
    B = m + float3(d.x * cos(a) - d.y * sin(a), d.x * sin(a) + d.y * cos(a), d.z + high);
  }}
}}"""


if __name__ == "__main__":
    print(code())
