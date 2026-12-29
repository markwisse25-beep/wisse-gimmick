"""Collision and print-mesh checks on the actual exported binary files.

Run with bpy + numpy for independent triangle intersection checks, or with
manifold3d + numpy for the route verification (both are usable separately).
"""

from pathlib import Path
import math
import struct
import json
import numpy as np

try:
    import bpy  # noqa: F401 - registers the mathutils module
    from mathutils.bvhtree import BVHTree
except ImportError:
    BVHTree = None
try:
    import manifold3d as md
except ImportError:
    md = None
assert BVHTree or md
root = Path(__file__).resolve().parents[1]
summary = json.loads((root / "models_summary.json").read_text())
dtype = np.dtype([("n", "<f4", (3,)), ("points", "<f4", (3, 3)), ("attr", "<u2")])


def read_stl(file):
    b = (root / "stl" / file).read_bytes()
    (n,) = struct.unpack_from("<I", b, 80)
    assert len(b) == 84 + 50 * n
    t = np.frombuffer(b, dtype=dtype, offset=84)
    v, i = np.unique(t["points"].reshape(-1, 3), axis=0, return_inverse=True)
    f = i.reshape(-1, 3)
    assert (
        len(v) - len(f) // 2 == 2
        and np.isfinite(v).all()
        and abs(v[:, 2].min()) < 1.0e-6
    )
    if BVHTree:
        tree = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
        assert not any(
            b > a and not set(f[a]).intersection(f[b]) for a, b in tree.overlap(tree)
        ), file
    if md:
        m = md.Manifold(md.Mesh(v, f.astype("I")))
        assert (
            m.status() == md.Error.NoError
            and len(m.decompose()) == 1
            and m.genus() == 0
            and m.volume() > 0
        )
    return (m if md else None), t["points"]


def verify_viewer(key, arrays):
    # The WebGL model must reproduce all triangles of its pair of STL files.
    data = (root / "assets" / (key + ".bin")).read_bytes()
    assert data[:4] == b"WUI1"
    ptr = 4
    for stl in arrays:
        n, nf, skin = struct.unpack_from("<III", data, ptr)
        pts = np.frombuffer(data, dtype="<f4", count=n * 8, offset=ptr + 12).reshape(
            n, 8
        )
        f = np.frombuffer(
            data, dtype="<u2", count=nf * 3, offset=ptr + 12 + n * 32
        ).reshape(nf, 3)
        assert 0 < skin < nf and np.array_equal(pts[f, :3], stl)
        ptr += 12 + n * 32 + nf * 6
    assert ptr == len(data)


def run_route(key, m, base, cap):
    seam = m["H_seam"]
    # Only the sleeve and socket can overlap after lift-off. Isolate the pin for
    # fine checks, and test the complete solids at every corner of the solution.
    # Eliminate the bearing face from min-gap calculations, since it should touch.
    sleeve = base.trim_by_plane((0, 0, 1), seam + 0.03).translate((0, 0, -seam))
    route = m["route"]
    clearance = 999
    n = 0
    for i, (angle, z) in enumerate(route):
        part = cap.rotate((0, 0, angle)).translate((0, 0, z))
        overlap = (sleeve ^ part).volume()
        assert overlap < 0.00002, (key, i, angle, z, overlap)
        if i == 0:
            continue
        pa, pz = route[i - 1]
        assert angle == pa or z == pz
        length = abs(angle - pa) * math.pi / 180 * 20 + abs(z - pz)
        steps = max(1, math.ceil(length / 0.45))
        for t in np.linspace(0, 1, steps + 1):
            moved = cap.rotate((0, 0, pa + (angle - pa) * t)).translate(
                (0, 0, pz + (z - pz) * t)
            )
            gap = sleeve.min_gap(moved, 0.51)
            assert gap > 0.32, (key, i, n, gap)
            clearance = min(clearance, gap)
            n += 1
    # The closed pin cannot turn freely through a wall or lift straight out.
    assert (sleeve ^ cap.rotate((0, 0, 360 / m["maze"]["cols"]))).volume() > 0.05
    straight_lifts = np.arange(0.0, m["H_core"], 0.5)
    assert any(
        (sleeve ^ cap.translate((0, 0, float(lift)))).volume() > 0.05
        for lift in straight_lifts
    )
    print(key, n, "motion samples, min clearance %.3f mm" % clearance, flush=True)


for name, config in summary.items():
    base, a = read_stl(config["base_stl"])
    cap, b = read_stl(config["cap_stl"])
    verify_viewer(name, [a, b])
    print(name, len(a) + len(b), "triangles checked", flush=True)
    if md:
        run_route(name, config, base, cap)
