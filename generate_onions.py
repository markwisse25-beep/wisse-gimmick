#!/usr/bin/env python3
"""Build the two puzzle parts and the identically triangulated viewer model, in mm.

Outer surface adapted from Kuutti Siitonen's Yellow Onion (Poly Haven, CC0).
The floor, trimmed neck, joint, sliding pin, chamber and maze are new geometry.
No image or network access needed to generate the parts.
"""

from pathlib import Path
from collections import Counter, deque
import json
import math
import random
import struct
import numpy as np
import manifold3d as md

ROOT = Path(__file__).resolve().parent
STL = ROOT / "stl"
ASSETS = ROOT / "assets"
M = md.Manifold


def generate_cylindrical_maze(cell_rows, cell_cols, seed):
    rng = random.Random(seed)
    H = 2 * cell_rows + 1
    W = 2 * cell_cols
    g = [["#" for _ in range(W)] for _ in range(H)]

    visited = [[False] * cell_cols for _ in range(cell_rows)]
    stack = [(0, 0)]
    visited[0][0] = True
    g[1][0] = "."

    while stack:
        idx = len(stack) - 1 if rng.random() < 0.72 else rng.randrange(len(stack))
        cr, cc = stack[idx]
        nbrs = []
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr = cr + dr
            nc = (cc + dc) % cell_cols
            if 0 <= nr < cell_rows and not visited[nr][nc]:
                nbrs.append((nr, nc, dr, dc))
        if not nbrs:
            stack.pop(idx)
            continue
        nr, nc, dr, dc = rng.choice(nbrs)
        wr = 2 * cr + 1 + dr
        wc = (2 * cc + dc) % W
        g[wr][wc] = "."
        g[2 * nr + 1][2 * nc] = "."
        visited[nr][nc] = True
        stack.append((nr, nc))

    best_dist = -1
    best_pair = (0, 0)
    for sc in range(cell_cols):
        sr_g, sc_g = 1, 2 * sc
        q = deque([(sr_g, sc_g, 0)])
        dist = {(sr_g, sc_g): 0}
        while q:
            r, c, d = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, (c + dc) % W
                if 0 <= nr < H and g[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = d + 1
                    q.append((nr, nc, d + 1))
        for ec in range(cell_cols):
            d = dist.get((H - 2, 2 * ec), -1)
            if d > best_dist:
                best_dist = d
                best_pair = (sc, ec)

    g[0][2 * best_pair[0]] = "."
    g[H - 1][2 * best_pair[1]] = "."
    return ["".join(row) for row in reversed(g)]


def verify_maze(grid_top_down):
    grid = list(reversed(grid_top_down))
    rows, cols = len(grid), len(grid[0])
    starts = [(0, c) for c in range(cols) if grid[0][c] == "."]
    exits = [(rows - 1, c) for c in range(cols) if grid[rows - 1][c] == "."]
    assert len(starts) == 1 and len(exits) == 1
    start, goal = starts[0], exits[0]

    q = deque([(start, [start])])
    seen = {start}
    shortest = None
    while q:
        (r, c), path = q.popleft()
        if (r, c) == goal:
            shortest = path
            continue
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, (c + dc) % cols
            if 0 <= nr < rows and grid[nr][nc] == "." and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append(((nr, nc), path + [(nr, nc)]))
    assert shortest is not None

    turns = 0
    for i in range(2, len(shortest)):
        dr1 = shortest[i - 1][0] - shortest[i - 2][0]
        dc1 = (shortest[i - 1][1] - shortest[i - 2][1] + cols // 2) % cols - cols // 2
        dr2 = shortest[i][0] - shortest[i - 1][0]
        dc2 = (shortest[i][1] - shortest[i - 1][1] + cols // 2) % cols - cols // 2
        if (dr1, dc1) != (dr2, dc2):
            turns += 1

    dead_ends = 0
    for r, c in seen:
        if (r, c) in (start, goal):
            continue
        deg = sum(
            1
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < rows and grid[r + dr][(c + dc) % cols] == "."
        )
        if deg == 1:
            dead_ends += 1

    return (
        grid,
        shortest,
        {
            "rows": rows,
            "cols": cols,
            "shortest_steps": len(shortest) - 1,
            "turns": turns,
            "dead_ends": dead_ends,
            "start_col": start[1],
            "exit_col": goal[1],
        },
    )


# Width, chamber radius, depth of a track, wall under track, maze rows/columns, seed
SIZES = {"golden_onion": (59.3, 13.0, 2.0, 1.8, 4, 13, 1682)}
SEAM_HEIGHT = 16.3
ROLL_FLOOR = 1.8
CEILING = 52.9
SEAT_R = 8.0
PIN_ARC = 9.5  # ~2.54 mm across at the tip, in a 13.85 degree track
RADIAL_PLAY = 0.40
PIN_HEIGHT = 1.96
PIN_CENTER = 2.55
TRACK_HEIGHT = 3.10
LAND_HEIGHT = 1.55
SEAM_TRIM = 0.16  # stock removed at the joint, faces touch when closed
SEGMENTS = 192


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def folded_neck(surface):
    """Continue the shoulder into a solid, tapered fold.

    A real dry stalk contains holes, flakes and paper-thin overhangs.
    Join the scan at its last convex section, retaining the actual outline and
    its UV edge. Narrow, twist, flatten and flare one continuous strip of skin.
    """
    top = 55.88
    mesh = surface.trim_by_plane((0, 0, -1), -top).to_mesh()
    p = mesh.vert_properties.copy()
    faces = mesh.tri_verts.copy()
    at_top = np.abs(p[:, 2] - top) < 0.00001
    faces = faces[~at_top[faces].all(axis=1)]
    # For each edge of the cut keep the real texture of the incident face.
    edges = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    edges = edges[at_top[edges].all(axis=1)]
    rim, inverse = np.unique(edges.ravel(), return_inverse=True)
    links = inverse.reshape((-1, 2))
    start = p[rim].astype(float)
    outline = start[:, :2]
    angles = np.arctan2(outline[:, 1], outline[:, 0])
    radius = np.linalg.norm(outline, axis=1)
    count = len(rim)
    # Spread the clustered short edges of the scan for a regular top.
    ordered, rank = np.unique(angles, return_inverse=True)
    even = (rank + 0.5) * math.tau / len(ordered) - math.pi
    phase = np.mean(
        ordered - ((np.arange(len(ordered)) + 0.5) * math.tau / len(ordered) - math.pi)
    )
    delta = even + phase - angles
    parts = [p]
    quads = [faces]
    edge = rim
    # height, mean radius, aspect ratio, centre x and y, twist, fold strength
    rings = [
        (0.62, 14.58, 0.998, 0.06, 0.04, 0.00, 0.014),
        (1.46, 12.36, 0.986, 0.21, 0.23, 0.012, 0.034),
        (2.40, 9.43, 0.97, 0.40, 0.48, 0.029, 0.056),
        (3.38, 6.98, 0.93, 0.70, 0.78, 0.073, 0.082),
        (4.44, 5.25, 0.875, 1.0, 1.06, 0.17, 0.103),
        (5.43, 4.42, 0.82, 1.40, 1.38, 0.29, 0.12),
        (6.50, 4.02, 0.76, 1.91, 1.69, 0.44, 0.145),
        (7.5, 3.92, 0.70, 2.74, 2.03, 0.72, 0.137),
        (8.82, 4.11, 0.66, 3.25, 2.22, 0.84, 0.143),
        (10.02, 4.36, 0.63, 3.76, 2.34, 0.92, 0.16),
        (10.33, 4.15, 0.62, 3.84, 2.38, 0.95, 0.148),
        (10.05, 3.42, 0.61, 3.84, 2.38, 0.95, 0.134),
        (9.83, 2.99, 0.60, 3.84, 2.38, 0.95, 0.113),
        (10.05, 2.43, 0.58, 3.84, 2.38, 0.95, 0.103),
        (9.63, 1.56, 0.60, 3.84, 2.38, 0.95, 0.093),
        (9.55, 0.97, 0.65, 3.84, 2.38, 0.95, 0.07),
    ]
    for i, (h, r, aspect, cx, cy, twist, fold) in enumerate(rings):
        t = smoothstep(h / 6.80)
        th = angles + t * delta
        a = th + twist
        waves = (
            0.9 * np.cos(5 * th + 0.35)
            + 0.55 * np.sin(8 * th + 0.2)
            + 0.32 * np.cos(11 * th + 0.9)
        )
        rr = r * (1 + fold * waves) + (radius - 16.10) * (1 - t) * r / 16.10
        local_x, local_y = rr * np.cos(a), rr * np.sin(a) * aspect
        tilt = 0.24
        x = cx + local_x * np.cos(tilt) - local_y * np.sin(tilt)
        y = cy + local_x * np.sin(tilt) + local_y * np.cos(tilt)
        cut = (
            0.50 * np.cos(4 * th + 0.6)
            + 0.36 * np.sin(7 * th)
            + 0.4 * np.sin(th)
            - 0.22 * local_x
        )
        z = top + h + cut * smoothstep((h - 6) / 4) * min(1, r / 3.5)
        ring = start.copy()
        ring[:, :3] = np.column_stack([x, y, z])
        # Colour on the cut fibres comes from a tawny patch in the same scan.
        if i >= 5:
            ring[:, 6] = 0.47 + 0.042 * np.cos(th) + 0.012 * np.sin(3 * th)
            ring[:, 7] = 0.58 - 0.007 * (h - 5) + 0.028 * np.sin(th)
        new = np.arange(count) + len(p) + i * count
        left, right = edge[links].T
        up_left, up_right = new[links].T
        quads.extend(
            [
                np.column_stack([right, left, up_left]),
                np.column_stack([right, up_left, up_right]),
            ]
        )
        parts.append(ring)
        edge = new
    centre = parts[-1][0].copy()
    centre[:3] = [3.84, 2.38, top + 9.1]
    left, right = edge[links].T
    quads.append(np.column_stack([right, left, np.full_like(left, new[-1] + 1)]))
    data = np.vstack([*parts, centre]).astype("f")
    faces = np.vstack(quads).astype("I")
    # Fair the shoulder-to-stem transition across UV splits before making the solid.
    coords, remap = np.unique(data[:, :3].astype(float), axis=0, return_inverse=True)
    links = remap[faces]
    aa, bb = links.ravel(), np.roll(links, 1, axis=1).ravel()
    weight = smoothstep((coords[:, 2] - top + 3.9) / 3.3) * smoothstep(
        (top + 4.9 - coords[:, 2]) / 4.0
    )
    degree = np.bincount(aa, minlength=len(weight)).clip(min=1)
    for k in range(9):
        delta = coords[bb] - coords[aa]
        avg = np.column_stack(
            [np.bincount(aa, v, minlength=len(weight)) / degree for v in delta.T]
        )
        coords += 0.48 * weight[:, None] * avg
    data[:, :3] = coords[remap]
    neck = md.Mesh(data, faces).merge()
    return M(neck)


def read_scan():
    # Keep the per-corner texture seams of the scan, including through booleans.
    ref = ROOT / "design/scan/yellow_onion"
    doc = json.loads(ref.with_suffix(".gltf").read_text())
    buf = ref.with_suffix(".bin").read_bytes()

    def attr(i, count):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(
            buf,
            "<f4" if a["componentType"] == 5126 else "<u2",
            count=a["count"] * count,
            offset=view["byteOffset"],
        ).reshape((-1, count))

    # From Y-up in metres to Z-up in millimetres. Attributes 3:6 are reserved for normals.
    p, n, uv, faces = attr(0, 3), attr(1, 3), attr(2, 2), attr(3, 1).reshape(-1, 3)
    p = p[:, [0, 2, 1]] * [1000, -1000, 1000]
    n = n[:, [0, 2, 1]] * [1, -1, 1]
    mesh = md.Mesh(
        np.column_stack([p, n, uv, np.ones(len(p))]).astype("f"), faces.astype("I")
    ).merge()
    raw = M(mesh)
    assert raw.status() == md.Error.NoError
    # The loose leaf and root filaments are too thin to print. Trim at one closed stalk.
    scan = raw.calculate_normals(50).smooth_by_normals().refine_to_length(1.05)
    scan = scan.trim_by_plane((0, 0, 1), 3.25).trim_by_plane((0, 0, -1), -68.15)
    assert scan.genus() == 0 and len(scan.decompose()) == 1

    def sculpt(points):
        x, y, z = points.T.copy()
        # Align the axis of the bulb, leaving the slight natural lean of the tied neck.
        x -= np.interp(
            z,
            [3, 10, 20, 30, 46, 57, 60, 62, 64, 68.15],
            [2.4, 2.1, 0.1, -0.35, -1.7, -2.8, -1.95, 0.25, 4.55, 5.6],
        )
        y -= np.interp(
            z,
            [3, 10, 20, 30, 46, 57, 60, 62, 64, 68.15],
            [5.1, 4.8, 3.8, 3.2, 1.9, 1.5, 2.0, 3.1, 6.6, 8.0],
        )
        h = (z - 3.25) + 0.62 * smoothstep((z - 57) / 10)
        # Very shallow, irregular vertical folds. Increase only near the stem.
        r = np.hypot(x, y)
        th = np.arctan2(
            y - 2.8 * smoothstep((h - 41) / 19), x - 3.3 * smoothstep((h - 43) / 19)
        )
        ang = th + 0.030 * np.sin(3 * th + z * 0.098) + 0.0018 * (z - 30)
        fold = (
            0.11 * np.sin(11 * ang + 0.8)
            + 0.065 * np.cos(23 * ang + 1.6)
            - (0.33 + 0.135 * smoothstep((h - 29) / 13))
            * ((0.5 + 0.5 * np.cos(17 * ang + 0.95 * np.sin(4 * ang))) ** 5)
            - 0.105 * ((0.5 + 0.5 * np.sin(31 * ang + 0.31 * np.sin(th * 7))) ** 3)
        )
        strength = smoothstep(h / 6) * (
            0.8 + 0.27 * smoothstep((h - 29) / 13) + 1.34 * smoothstep((h - 40) / 18)
        )
        # Fade at the axis to keep the surface regular.
        relief = fold * strength * smoothstep(r / 8)
        # Limit the first few layers of overhang and leave a stable flat base.
        r2 = np.minimum(r + relief, 21.8 + 1.18 * h)
        x *= r2 / np.maximum(r, 1e-6)
        y *= r2 / np.maximum(r, 1e-6)
        return np.column_stack((x, y, h))

    bulb = folded_neck(scan.warp_batch(sculpt))
    x0, y0, z0, x1, y1, z1 = bulb.bounding_box()
    return bulb.translate((0, 0, -z0)).scale(
        (1 / (x1 - x0), 1 / (x1 - x0), 1 / (z1 - z0))
    )


def lathe(profile, n=SEGMENTS, arc=360.0):
    return M.revolve(md.CrossSection([profile]), n, arc)


def groove_grid(grid):
    # Angular cell 0 is centred on the start of the wrapped maze before alignment.
    heights = [
        TRACK_HEIGHT if i == 0 or i % 2 else LAND_HEIGHT for i in range(len(grid))
    ]
    heights[-1] = 2.15
    edges = np.cumsum([PIN_CENTER - TRACK_HEIGHT / 2] + heights)
    return edges, 360.0 / len(grid[0])


def mechanism(grid, stats, chamber, depth, wall):
    radius = chamber + wall + depth
    bore = radius + RADIAL_PLAY
    z, step = groove_grid(grid)
    h = float(z[-1])
    # Each row has an exact flat-bottom channel. Single sectors share vertices,
    # including the transition across the 360° boundary.
    cols = len(grid[0])
    sub = 12
    N = cols * sub
    tris, verts, lookup = [], [], {}

    def v(j, i, k):
        key = (j % N, i, k)
        if key not in lookup:
            theta = math.tau * ((j % N) / N - (stats["start_col"] + 0.5) / cols)
            r = [radius - depth, radius, chamber][k]
            lookup[key] = len(verts)
            verts.append((r * math.cos(theta), r * math.sin(theta), float(z[i])))
        return lookup[key]

    def quad(a, b, c, d):
        tris.extend([(a, b, c), (a, c, d)])

    for j in range(N):
        for i, row in enumerate(grid):
            k = int(row[j // sub] == "#")
            left = int(row[((j - 1) % N) // sub] == "#")
            below = int(grid[i - 1][j // sub] == "#") if i else 2
            quad(v(j, i, k), v(j + 1, i, k), v(j + 1, i + 1, k), v(j, i + 1, k))
            if left != k:
                quad(v(j, i, left), v(j, i, k), v(j, i + 1, k), v(j, i + 1, left))
            if i == 0:
                quad(v(j, i, 2), v(j + 1, i, 2), v(j + 1, i, 0), v(j, i, 0))
                below = 0
            if below != k:
                quad(v(j, i, below), v(j + 1, i, below), v(j + 1, i, k), v(j, i, k))
            if i == len(grid) - 1:
                if k:
                    quad(
                        v(j, i + 1, 1),
                        v(j + 1, i + 1, 1),
                        v(j + 1, i + 1, 0),
                        v(j, i + 1, 0),
                    )
                quad(
                    v(j, i + 1, 0),
                    v(j + 1, i + 1, 0),
                    v(j + 1, i + 1, 2),
                    v(j, i + 1, 2),
                )
        quad(v(j, 0, 2), v(j, len(grid), 2), v(j + 1, len(grid), 2), v(j + 1, 0, 2))
    sleeve = M(md.Mesh(np.array(verts, "f"), np.array(tris, "I")))
    # Sleeve bottom and top need a split at groove depth beside each channel.
    if sleeve.status() != md.Error.NoError:
        raise ValueError(f"Maze shell: {sleeve.status()}")
    socket = lathe(
        [
            (0, -2),
            (bore + 0.55, -2),
            (bore + 0.55, 0),
            (bore, 0.55),
            (bore, h + 1.0),
            (SEAT_R, CEILING - SEAM_HEIGHT),
            (0, CEILING - SEAM_HEIGHT),
        ]
    )
    # Chamfer all four edges of the guide. The body of the pin is 1.96 mm high,
    # leaving 0.57 mm in either direction within a 3.10 mm channel.
    lo, hi = PIN_CENTER - PIN_HEIGHT / 2, PIN_CENTER + PIN_HEIGHT / 2
    tip = radius - depth + 0.53
    pin = lathe(
        [
            (tip, lo + 0.27),
            (tip + 0.38, lo),
            (bore + 0.45, lo),
            (bore + 0.45, hi),
            (tip + 0.38, hi),
            (tip, hi - 0.27),
        ],
        240,
        PIN_ARC,
    ).rotate((0, 0, -PIN_ARC / 2))
    return sleeve, socket, pin, radius, h


def as_arrays(part):
    # Same float32 coordinates for the STL and the indexed viewer mesh.
    mesh = part.calculate_normals(37).to_mesh()
    props = mesh.vert_properties.copy()
    faces = mesh.tri_verts.copy()
    assert np.isfinite(props).all() and np.all(faces < len(props))
    skin = np.all(props[faces, 8] > 0.5, axis=1)
    assert np.any(skin) and not np.all(skin)
    return props[:, :8], np.vstack([faces[skin], faces[~skin]]), int(skin.sum())


def store_part(name, part):
    assert (
        part.status() == md.Error.NoError
        and part.genus() == 0
        and len(part.decompose()) == 1
    )
    props, faces, skin_n = as_arrays(part)
    triangles = props[faces, :3]
    normals = np.cross(
        triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    )
    length = np.linalg.norm(normals, axis=1)
    assert np.all(length > 0), (name, "degenerate triangles", np.sum(length == 0))
    records = np.empty(
        len(faces),
        dtype=[("n", "<f4", (3,)), ("points", "<f4", (3, 3)), ("attr", "<u2")],
    )
    records["n"] = normals / length[:, None]
    records["points"] = triangles
    records["attr"] = 0

    # A printable STL has paired, opposed edges after float32 serialization.
    unique, idx = np.unique(props[:, :3], axis=0, return_inverse=True)
    f = idx[faces]
    edges = Counter(
        (int(a), int(b)) for loop in f for a, b in zip(loop, loop[[1, 2, 0]])
    )
    assert all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items()), name
    assert len(unique) - len(edges) // 2 + len(f) == 2
    with (STL / (name + ".stl")).open("wb") as out:
        out.write(("Wisse Onions | " + name + " | mm").encode("ascii").ljust(80))
        out.write(struct.pack("<I", len(faces)))
        out.write(records.tobytes())
    assert len(props) < 65536
    return (
        struct.pack("<III", len(props), len(faces), skin_n)
        + np.ascontiguousarray(props, dtype="<f4").tobytes()
        + np.ascontiguousarray(faces, dtype="<u2").tobytes()
    )


def solution_path(route, grid):
    z, step = groove_grid(grid)
    result = []
    angle = 0
    prev_col = route[0][1]
    cols = len(grid[0])
    for row, col in route:
        angle += ((col - prev_col + cols // 2) % cols - cols // 2) * step
        prev_col = col
        result.append(
            [round(angle, 4), round(float((z[row] + z[row + 1]) / 2 - PIN_CENTER), 3)]
        )
    result.append([round(angle, 4), round(float(z[-1] + 0.5), 3)])
    return result


def seam_bevel(solid, z):
    # Break the lower perimeter edge without rounding the inner socket.
    def inset(p):
        r = np.linalg.norm(p[:, :2], axis=1)
        w = 0.205 * np.maximum(1.0 - np.abs(p[:, 2] - z) / 0.85, 0.0) ** 2
        p[:, :2] *= (1.0 - w / np.maximum(r, 1e-5))[:, None]
        return p

    return solid.warp_batch(inset)


def build(which, bulb):
    width, cavity, depth, wall, m, n, seed = SIZES[which]
    seam = SEAM_HEIGHT
    grid, route, stats = verify_maze(generate_cylindrical_maze(m, n, seed))
    sleeve, socket, pin, radius, height = mechanism(grid, stats, cavity, depth, wall)
    def shoulder(p):
        # Higher shoulders make room for a wrapped mini roll inside the cap.
        # Compress only the dry stalk. Keep a monotonic height profile.
        p[:, 2] = np.interp(
            p[:, 2],
            [0, 15, 30, 42, 47, 49.4, 51, 53, width],
            [0, 15, 30.8, 43.9, 50.3, 53.3, 54.75, 56.0, 59.65],
        )
        return p

    shell = bulb.scale(width).warp_batch(shoulder)
    # The outer skin sweeps down to a tiny shadow line. Both pieces bear against
    # a flat annulus just inside that lip, so the pin is centred when seated.
    top = shell.trim_by_plane((0, 0, 1), seam + SEAM_TRIM).translate(
        (0, 0, -seam - SEAM_TRIM)
    )
    bottom = seam_bevel(shell, seam).trim_by_plane((0, 0, -1), -seam)
    spigot = lathe(
        [(0, -0.8), (radius, -0.8), (radius, 1.0), (0, 1.0)], len(grid[0]) * 12
    )
    blank = bottom + ((spigot + sleeve).translate((0, 0, seam)))
    floor = 2.4
    cutter = lathe(
        [
            (0, ROLL_FLOOR),
            (SEAT_R, ROLL_FLOOR),
            (SEAT_R + 0.6, floor),
            (cavity - 0.55, floor),
            (cavity, floor + 0.55),
            (cavity, seam + height - 0.6),
            (cavity + 0.55, seam + height),
            (cavity + 0.55, seam + height + 1.0),
            (0, seam + height + 1.0),
        ],
        len(grid[0]) * 12,
    )
    base = (blank - cutter).remove_degenerates()
    cap = ((top - socket) + pin).remove_degenerates()
    print(
        which,
        "shell",
        shell.num_tri(),
        "base",
        base.num_tri(),
        "cap",
        cap.num_tri(),
        "top margin",
        round(59.65 - SEAM_TRIM - CEILING, 2),
    )
    assert (base ^ cap.translate((0, 0, seam))).volume() < 1e-5
    assert (sleeve ^ pin).volume() < 1e-5
    view = (
        b"WUI1"
        + store_part(which + "_onderkant", base)
        + store_part(which + "_bovenkap", cap)
    )
    (ASSETS / (which + ".bin")).write_bytes(view)
    dims = np.array([base.bounding_box(), cap.translate((0, 0, seam)).bounding_box()])
    xyz = np.round(dims[:, 3:].max(0) - dims[:, :3].min(0), 1).tolist()
    assert max(xyz) <= 60
    assert stats["shortest_steps"] >= 75 and stats["turns"] >= 24
    return dict(
        outer_diam_mm=xyz[0],
        size_mm=xyz,
        total_height_mm=xyz[2],
        H_seam=seam,
        H_core=round(height, 2),
        cavity_diam_mm=cavity * 2,
        cavity_height_mm=round(seam + height - floor, 2),
        axial_space_mm=round(CEILING - ROLL_FLOOR, 2),
        seat_diam_mm=SEAT_R * 2,
        radial_gap_mm=RADIAL_PLAY,
        channel_height_mm=TRACK_HEIGHT,
        pin_height_mm=PIN_HEIGHT,
        pin_angle_deg=PIN_ARC,
        wall_mm=wall,
        groove_depth_mm=depth,
        volume_cm3=round((base.volume() + cap.volume()) / 1000.0, 2),
        maze=stats,
        route=solution_path(route, grid),
        base_stl=which + "_onderkant.stl",
        cap_stl=which + "_bovenkap.stl",
    )


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    STL.mkdir(exist_ok=True)
    scan = read_scan()
    summary = {name: build(name, scan) for name in SIZES}
    (ROOT / "models_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
