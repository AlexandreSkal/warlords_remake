"""Is the shader code of site_move.py the movement of going_up.py? It is compiled as C++ and compared corner by corner.

    python3 verify_site_move.py <tower-going-up.npz>"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import going_up as up
import site_move

w = up.Works()
for k, v in np.load(sys.argv[1]).items():
    setattr(w, k, v)
w.prepare()
body = re.sub(r"\b(float[34])\((?=[^)])", r"make_\1(", site_move.code().replace("return GONE", "return make_float3(0, 0, -1e6f)"))
CODE = """
#include <cmath>
#include <cstdio>
#include <vector>
typedef float float2 __attribute__((ext_vector_type(2))); typedef float float3 __attribute__((ext_vector_type(3))); typedef float float4 __attribute__((ext_vector_type(4)));
static float3 make_float3(float x, float y, float z) { float3 v; v.x = x; v.y = y; v.z = z; return v; }
static float4 make_float4(float x, float y, float z, float w) { float4 v; v.x = x; v.y = y; v.z = z; v.w = w; return v; }
static float saturate(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static float frac(float x) { return x - floorf(x); }
static float lerp(float a, float b, float t) { return a + (b - a) * t; }
static float max(float a, float b) { return a > b ? a : b; }
static float min(float a, float b) { return a < b ? a : b; }
using std::sin; using std::cos; using std::abs; using std::round;
static float3 at(float P, float3 A, float2 Hours, float2 Path, float2 More, float Kind) {""" + body + """
return B; }
int main() {
  int n, m; fread(&n, 4, 1, stdin); fread(&m, 4, 1, stdin);
  std::vector<float> d(n * 10), p(m); fread(d.data(), 4, d.size(), stdin); fread(p.data(), 4, m, stdin);
  for (float P : p) for (int i = 0; i < n; i++) {
    float* v = &d[i * 10]; float2 h, s, o; h.x = v[3]; h.y = v[4]; s.x = v[5]; s.y = v[6]; o.x = v[7]; o.y = v[8];
    float3 r = at(P, make_float3(v[0], v[1], v[2]), h, s, o, v[9]); float out[3] = {r.x, r.y, r.z}; fwrite(out, 4, 3, stdout);
  }
}"""
o = w.owner
data = np.c_[w.co, w.start[o], w.end[o], w.path[:, :2], w.path[:, 2], (w.dur * np.where(w.leaves, 1, -1))[o], w.kind].astype(np.float32)
moments = np.random.default_rng(1).uniform(0, 1, 300).astype(np.float32)
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "a.cpp").write_text(CODE)
    subprocess.run(["clang++", "-O2", "-w", "-o", f"{tmp}/a", f"{tmp}/a.cpp"], check=True)
    out = subprocess.run([f"{tmp}/a"], input=np.array([len(data), len(moments)], np.int32).tobytes() + data.tobytes() + moments.tobytes(), capture_output=True, check=True).stdout
got = np.frombuffer(out, np.float32).reshape(len(moments), -1, 3)
worst, flips = 0, 0
for p, g in zip(moments, got):
    there = w.there(float(p))[o]
    flips += (there != (g[:, 2] > -1e5)).sum()
    both = there & (g[:, 2] > -1e5)
    worst = max(worst, np.abs(w.at(float(p))[both] - g[both]).max(initial=0))
print(f"worst {worst * 1000:.2f} mm, {flips} corners there at another time, {len(moments)} moments")
assert worst < .005 and flips == 0
print("ok")
