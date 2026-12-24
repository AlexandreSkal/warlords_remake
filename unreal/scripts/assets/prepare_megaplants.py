#!/usr/bin/env python3
"""Turn Quixel Megaplants (USD, one zip per plant) into light static trees
that Unreal imports as Nanite assemblies (T178).

The packs are made for wind: every twig has a skeleton, and leaves and petals
are real geometry. The RTS camera is far, so this drops the skeletons, bakes
twigs of twigs into one part, and thins out very dense blossom: it keeps some
of the petals and makes them larger. Materials are only two names, Leaf and
Bark; the packs carry no pictures.

Usage: prepare_megaplants.py <folder with the unpacked plants> <out folder>
Needs pxr; on this machine run it with LD_PRELOAD=/usr/lib/libjemalloc.so.2
"""
import os
import sys

import numpy as np
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, Vt

PLANTS = {
    "Pine_C": "tree_aleppo_pine_01/Tree_Aleppo_Pine_01_C.usd", "Pine_D": "tree_aleppo_pine_01/Tree_Aleppo_Pine_01_D.usd",
    "Beech_A": "tree_european_beech_saplings_01/Tree_European_Beech_Saplings_01_A.usd",
    "Beech_B": "tree_european_beech_saplings_01/Tree_European_Beech_Saplings_01_B.usd",
    "Cherry_B": "tree_yoshino_cherry_01/Tree_Yoshino_Cherry_01_B.usd", "Cherry_C": "tree_yoshino_cherry_01/Tree_Yoshino_Cherry_01_C.usd",
}
MOST = 20000  # leaf triangles in one part before its leaves are thinned


def matrices(instancer):
    """One 4 x 4 per instance, for row vectors, without the prototype's own transform."""
    return np.array(instancer.ComputeInstanceTransformsAtTime(0, 0, UsdGeom.PointInstancer.ExcludeProtoXform), float)


def triangles(mesh):
    """Points, triangles and whether each is a leaf, of one mesh."""
    p = np.array(mesh.GetPointsAttr().Get(), float)
    counts = np.array(mesh.GetFaceVertexCountsAttr().Get())
    index = np.array(mesh.GetFaceVertexIndicesAttr().Get())
    leaf = np.zeros(len(counts), bool)
    for sub in UsdGeom.Subset.GetAllGeomSubsets(mesh):
        if sub.GetPrim().GetName().startswith("TwoSided"):
            leaf[np.array(sub.GetIndicesAttr().Get())] = True
    start = np.concatenate([[0], np.cumsum(counts)[:-1]])
    tris, kinds = [], []
    for k in range(1, counts.max() - 1):  # a fan for every face
        has = counts > k + 1
        s = start[has]
        tris.append(np.stack([index[s], index[s + k], index[s + k + 1]], 1))
        kinds.append(leaf[has])
    tris = np.concatenate(tris)
    if mesh.GetOrientationAttr().Get() == "leftHanded":
        tris = tris[:, ::-1]  # or every leaf is lit from the inside and turns black
    return p, tris, np.concatenate(kinds)


def move(p, m):
    return p @ m[:3, :3] + m[3, :3]


def join(parts):
    ps, ts, ls, n = [], [], [], 0
    for p, t, l in parts:
        ps.append(p), ts.append(t + n), ls.append(l)
        n += len(p)
    return np.concatenate(ps), np.concatenate(ts), np.concatenate(ls)


def gather(prim, top):
    """Everything drawn under a prototype, in its own space, nested instances baked."""
    cache, parts = UsdGeom.XformCache(0), []
    here = np.array(cache.GetLocalToWorldTransform(top), float)
    it = iter(Usd.PrimRange(prim, Usd.TraverseInstanceProxies()))
    for q in it:
        rel = np.array(cache.GetLocalToWorldTransform(q), float) @ np.linalg.inv(here)
        if q.IsA(UsdGeom.PointInstancer):
            it.PruneChildren()
            inst = UsdGeom.PointInstancer(q)
            protos = [gather(q.GetStage().GetPrimAtPath(t), q.GetStage().GetPrimAtPath(t)) for t in inst.GetPrototypesRel().GetTargets()]
            for i, m in zip(inst.GetProtoIndicesAttr().Get(), matrices(inst)):
                p, t, l = protos[i]
                parts.append((move(move(p, m), rel), t, l))
        elif q.IsA(UsdGeom.Mesh):
            p, t, l = triangles(UsdGeom.Mesh(q))
            parts.append((move(p, rel), t, l))
    return join(parts)


def thin(p, t, leaf, rng):
    """Keep some whole leaves or petals, enlarged so the crown stays as full."""
    n = leaf.sum()
    if n <= MOST:
        return p, t, leaf
    root = np.arange(len(p))  # connected pieces: each point takes its piece's lowest number
    lt = t[leaf]
    while True:
        low = root[lt].min(1)
        new = root.copy()
        for k in range(3):
            np.minimum.at(new, lt[:, k], low)
        new = new[new]
        if (new == root).all():
            break
        root = new
    pieces = np.unique(root[lt[:, 0]])
    share = MOST / n
    kept = np.zeros(len(p), bool)
    kept[pieces[rng.random(len(pieces)) < share]] = True
    size = np.bincount(root, minlength=len(p))[:, None]
    centre = np.stack([np.bincount(root, p[:, k], len(p)) for k in range(3)], 1) / np.maximum(size, 1)
    grown = p.copy()
    pts = np.unique(lt)
    grown[pts] = centre[root[pts]] + (p[pts] - centre[root[pts]]) * min(share ** -0.5, 2.2)
    bark = t[~leaf]
    keep = lt[kept[root[lt[:, 0]]]]
    q = np.concatenate([p, grown])  # bark keeps its place even where it shares points
    return q, np.concatenate([bark, keep + len(p)]), np.arange(len(bark) + len(keep)) >= len(bark)


def write_mesh(stage, path, p, t, leaf, scale):
    used, t = np.unique(t, return_inverse=True)
    p, t = p[used] * scale, t.reshape(-1, 3)
    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(p.astype(np.float32)))
    mesh.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(t), 3, np.int32)))
    mesh.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(t.astype(np.int32).ravel()))
    mesh.CreateSubdivisionSchemeAttr("none")
    # Rounded normals: light falls over a leaf as over the twig it is on.
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    vn = np.stack([np.bincount(t.ravel(), np.repeat(n[:, k], 3), len(p)) for k in range(3)], 1)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
    mesh.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(vn.astype(np.float32)))
    mesh.SetNormalsInterpolation("vertex")
    for name, faces in (("Leaf", np.nonzero(leaf)[0]), ("Bark", np.nonzero(~leaf)[0])):
        if len(faces):
            sub = UsdGeom.Subset.CreateGeomSubset(mesh, name, "face", Vt.IntArray.FromNumpy(faces.astype(np.int32)), "materialBind", "partition")
            UsdShade.MaterialBindingAPI.Apply(sub.GetPrim()).Bind(UsdShade.Material.Get(stage, f"/{path.split('/')[1]}/Materials/{name}"))
    return len(t)


def convert(name, source, out, rng):
    src = Usd.Stage.Open(source)
    unit = UsdGeom.GetStageMetersPerUnit(src) * 100
    tops = [p for p in Usd.PrimRange(src.GetPseudoRoot()) if p.IsA(UsdGeom.PointInstancer) and p.GetName().endswith("_Instancer")
            and p.GetParent().GetParent().IsPseudoRoot()]
    inst = UsdGeom.PointInstancer(tops[0])
    root = tops[0].GetParent()
    st = Usd.Stage.CreateNew(os.path.join(out, name + ".usdc"))
    UsdGeom.SetStageUpAxis(st, UsdGeom.GetStageUpAxis(src))
    UsdGeom.SetStageMetersPerUnit(st, 0.01)
    top = UsdGeom.Xform.Define(st, "/" + name).GetPrim()
    st.SetDefaultPrim(top)
    top.SetMetadata("apiSchemas", Sdf.TokenListOp.Create(prependedItems=["NaniteAssemblyRootAPI"]))
    top.CreateAttribute("unreal:naniteAssembly:meshType", Sdf.ValueTypeNames.Token, False, Sdf.VariabilityUniform).Set("staticMesh")
    for m, c in (("Leaf", (0.09, 0.15, 0.02)), ("Bark", (0.14, 0.07, 0.03))):
        mat = UsdShade.Material.Define(st, f"/{name}/Materials/{m}")
        sh = UsdShade.Shader.Define(st, f"/{name}/Materials/{m}/Shader")
        sh.CreateIdAttr("UsdPreviewSurface")
        sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*c))
        mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), "surface")
    ids = np.array(inst.GetProtoIndicesAttr().Get())
    where = matrices(inst) @ np.array(UsdGeom.XformCache(0).GetLocalToWorldTransform(tops[0]), float)
    new = UsdGeom.PointInstancer.Define(st, f"/{name}/Twigs")
    # The trunk, the mesh beside the instancer, is one more part: Unreal leaves
    # out what is not instanced.
    trunk = next(q for q in root.GetChildren() if q.GetName().endswith("_Geo"))
    total = shown = write_mesh(st, f"/{name}/Twigs/Prototypes/Trunk", *gather(trunk, root), unit)
    new.GetPrototypesRel().AddTarget(f"/{name}/Twigs/Prototypes/Trunk")
    number = {-1: 0}
    for i, target in enumerate(inst.GetPrototypesRel().GetTargets()):
        if not (ids == i).any():
            continue
        proto = src.GetPrimAtPath(target)
        path = f"/{name}/Twigs/Prototypes/Twig_{i:02d}"
        faces = write_mesh(st, path, *thin(*gather(proto, proto), rng), unit)
        number[i] = len(number)
        new.GetPrototypesRel().AddTarget(path)
        total += faces
        shown += faces * int((ids == i).sum())
    ids, m = np.append(ids, -1), np.concatenate([where, np.eye(4)[None]])
    size = np.linalg.norm(m[:, :3, :3], axis=2)
    quats = [Gf.Matrix4d(*np.block([[a[:3, :3] / s[:, None], np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]).ravel().tolist())
             .ExtractRotationQuat() for a, s in zip(m, size)]
    new.CreateProtoIndicesAttr(Vt.IntArray([number[i] for i in ids]))
    new.CreatePositionsAttr(Vt.Vec3fArray.FromNumpy((m[:, 3, :3] * unit).astype(np.float32)))
    new.CreateScalesAttr(Vt.Vec3fArray.FromNumpy(size.astype(np.float32)))
    new.CreateOrientationsAttr(Vt.QuathArray([Gf.Quath(q) for q in quats]))
    st.Save()
    height = np.array(UsdGeom.Mesh(st.GetPrimAtPath(f"/{name}/Twigs/Prototypes/Trunk")).GetPointsAttr().Get())[:, 1].max()
    print(f"{name}: {height / 100:.1f} m tall, {len(ids) - 1} twigs, {total} triangles stored, {shown / 1e6:.1f} M shown")


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    for plant, file in PLANTS.items():
        convert(plant, os.path.join(sys.argv[1], file), sys.argv[2], np.random.default_rng(5))
