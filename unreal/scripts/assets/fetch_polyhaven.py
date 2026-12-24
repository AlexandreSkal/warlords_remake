#!/usr/bin/env python3
"""Download the Poly Haven assets used by the Dark Plains map (T126 spike).

Poly Haven assets are CC0 (public domain): https://polyhaven.com/license.
Files go to WarlordsSpike/SourceArt/PolyHaven/<asset>/ (gitignored) with a
source.json recording the asset page, licence and downloaded files.
Already downloaded files with the expected size are skipped.

Usage: python3 fetch_polyhaven.py [asset ...]   (default: all of ASSETS)
"""
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "WarlordsSpike", "SourceArt", "PolyHaven")
API = "https://api.polyhaven.com/files/"
UA = {"User-Agent": "asset-fetch/1.0"}

# asset id -> (kind, resolution)
ASSETS = {
    # ground layers
    "sparse_grass": ("texture", "2k"),
    "forest_leaves_04": ("texture", "2k"),
    "brown_mud_leaves_01": ("texture", "2k"),
    "mossy_rock": ("texture", "2k"),
    # terrain look study (T146)
    "leafy_grass": ("texture", "2k"),
    "brown_mud_02": ("texture", "2k"),
    "brown_mud_03": ("texture", "2k"),
    "brown_mud_rocks_01": ("texture", "2k"),
    "burned_ground_01": ("texture", "2k"),
    "aerial_beach_01": ("texture", "2k"),
    "coast_sand_01": ("texture", "2k"),
    "dry_ground_rocks": ("texture", "2k"),
    "snow_02": ("texture", "2k"),
    "snow_field_aerial": ("texture", "2k"),
    "rocky_terrain_02": ("texture", "2k"),
    "namaqualand_boulder_03": ("model", "1k"),
    "namaqualand_stones_01": ("model", "1k"),
    "dry_branches_medium_01": ("model", "1k"),
    "weed_plant_02": ("model", "1k"),
    # scatter
    "fir_tree_01": ("model", "1k"),
    "fir_sapling_medium": ("model", "1k"),
    "dead_tree_trunk_02": ("model", "2k"),
    "tree_stump_01": ("model", "2k"),
    "rock_moss_set_01": ("model", "2k"),
    # War for Westeros map (T269)
    "rock_moss_set_02": ("model", "2k"),
    "rock_face_01": ("model", "2k"),
    "rock_face_02": ("model", "2k"),
    "rock_07": ("model", "1k"),
    "rock_09": ("model", "1k"),
    "namaqualand_boulder_04": ("model", "1k"),
    "namaqualand_boulder_05": ("model", "1k"),
    "namaqualand_cliff_01": ("model", "2k"),
    "namaqualand_cliff_02": ("model", "2k"),
    "fern_02": ("model", "1k"),
    "island_tree_02": ("model", "1k"),
    "othonna_cerarioides": ("model", "1k"),
    "searsia_burchellii": ("model", "1k"),
    "searsia_lucida": ("model", "1k"),
    "wild_rooibos_bush": ("model", "1k"),
    "quiver_tree_01": ("model", "1k"),
    "quiver_tree_02": ("model", "1k"),
    "aerial_rocks_02": ("texture", "2k"),
    "sandy_gravel_02": ("texture", "2k"),
}
# texture maps: Unreal wants DirectX normals; ARM packs AO, roughness, metal
TEXTURE_MAPS = {"diff": ("Diffuse", "diffuse"), "nor_dx": ("nor_dx",), "arm": ("arm",)}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r:
        return json.load(r)


def download(url, path, size):
    if os.path.exists(path) and os.path.getsize(path) == size:
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    os.replace(tmp, path)
    return True


def files_for(asset, kind, res, info):
    """Yield (relative path, url, size)."""
    if kind == "model":
        e = info["fbx"][res]["fbx"]
        yield os.path.basename(e["url"]), e["url"], e["size"]
        for rel, inc in e.get("include", {}).items():
            yield rel, inc["url"], inc["size"]
    else:
        for short, keys in TEXTURE_MAPS.items():
            key = next(k for k in keys if k in info)
            fmt = "jpg" if "jpg" in info[key][res] else "png"
            e = info[key][res][fmt]
            yield f"{asset}_{short}_{res}.{fmt}", e["url"], e["size"]


def main():
    names = sys.argv[1:] or list(ASSETS)
    for asset in names:
        kind, res = ASSETS[asset]
        info = get_json(API + asset)
        folder = os.path.join(OUT, asset)
        got = []
        for rel, url, size in files_for(asset, kind, res, info):
            new = download(url, os.path.join(folder, rel), size)
            got.append({"file": rel, "url": url, "bytes": size})
            print(f"{'got ' if new else 'have'} {asset}/{rel} ({size / 1e6:.1f} MB)")
        json.dump({"asset": asset, "page": f"https://polyhaven.com/a/{asset}",
                   "license": "CC0 1.0 (https://polyhaven.com/license)",
                   "kind": kind, "resolution": res, "files": got},
                  open(os.path.join(folder, "source.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
