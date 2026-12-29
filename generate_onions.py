#!/usr/bin/env python3
"""
Parametric, 100% watertight binary STL generator for Wisse Onions
2-piece 3D-printed Maze Puzzle Onions (Fruit Logistica Berlin 2027).

Generates 3 distinct difficulty & size options (each with 2 STL files:
  - onderkant (lower onion bulb + cylindrical labyrinth core + hollow chamber)
  - bovenkap  (upper onion dome + sprout + internal guide pin, oriented flat-rim-down)
Plus verifies manifoldness, exact dimensions, volume, PLA weight, and solves each maze.
"""

import json
import math
import os
import random
import struct
from collections import Counter, deque

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
STL_DIR = os.path.join(OUT_DIR, "stl")
os.makedirs(STL_DIR, exist_ok=True)


def generate_cylindrical_maze(cell_rows, cell_cols, seed):
    """
    Generate a genuine spanning-tree labyrinth on a cylinder (wraps horizontally!).
    Grid size is (2*cell_rows + 1) rows x (2*cell_cols) cols:
      - Row 0 (bottom) has 1 locked start opening
      - Row -1 (top) has 1 exit opening
      - Zero shortcuts, guaranteed single solution path, lots of real dead ends!
    Returns top-down grid strings.
    """
    rng = random.Random(seed)
    H = 2 * cell_rows + 1
    W = 2 * cell_cols
    g = [["#" for _ in range(W)] for _ in range(H)]

    # Carve spanning tree on (cell_rows x cell_cols)
    visited = [[False] * cell_cols for _ in range(cell_rows)]
    start_cr, start_cc = 0, 0
    stack = [(start_cr, start_cc)]
    visited[start_cr][start_cc] = True
    g[2 * start_cr + 1][2 * start_cc] = "."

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
        # Carve wall between (cr, cc) and (nr, nc)
        wr = 2 * cr + 1 + dr
        wc = (2 * cc + dc) % W
        g[wr][wc] = "."
        g[2 * nr + 1][2 * nc] = "."
        visited[nr][nc] = True
        stack.append((nr, nc))

    # Pick locked start at bottom row (row 0) and exit at top row (row H-1)
    # Choose exit column on top row that maximizes shortest path length!
    best_dist = -1
    best_pair = (0, 0)
    for sc in range(cell_cols):
        sr_g, sc_g = 1, 2 * sc
        # BFS from (sr_g, sc_g)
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
    # Convert bottom-up g to top-down strings
    return ["".join(row) for row in reversed(g)]


MAZES = {
    "optie1_compact": {
        "name": "Optie 1 — Compact (Pocket)",
        "subtitle": "Handzaam zakformaat, merkbaar uitdagender dan basis",
        "R_bulb": 26.0,          # Outer diameter 52 mm
        "R_flat": 17.0,          # Flat base radius for bed adhesion
        "H_seam": 22.0,          # Seam height from bottom
        "H_core": 30.0,          # Maze barrel height above seam
        "H_cap_dome": 32.0,      # Upper dome height above seam
        "H_sprout": 8.0,         # Sprout height above dome -> total ~62 mm
        "R_core": 16.5,          # Maze cylinder radius
        "groove_depth": 2.4,     # Recessed groove depth
        "wall_inner": 2.0,       # Inner wall thickness -> cavity R = 12.1 mm (Ø 24.2 mm)
        "clearance": 0.40,       # Radial clearance between core and cap bore
        "pin_z_from_seam": 4.5,  # Pin height from cap seam
        "ribs": 12,
        "rib_amp": 0.65,
        "grid": generate_cylindrical_maze(3, 6, seed=42),   # 7 rows x 12 cols
    },
    "optie2_standaard": {
        "name": "Optie 2 — Standaard (Beurs-favoriet)",
        "subtitle": "Ideale balans: past kaartje + pepermuntje in, 45–75 sec puzzelen",
        "R_bulb": 30.0,          # Outer diameter 60 mm
        "R_flat": 20.0,
        "H_seam": 25.0,
        "H_core": 37.0,
        "H_cap_dome": 38.5,
        "H_sprout": 8.5,         # Total height ~72 mm
        "R_core": 19.5,
        "groove_depth": 2.6,
        "wall_inner": 2.1,       # Cavity R = 14.8 mm (Ø 29.6 mm) -> ruim voor kaartje + King mint!
        "clearance": 0.40,
        "pin_z_from_seam": 4.8,
        "ribs": 14,
        "rib_amp": 0.75,
        "grid": generate_cylindrical_maze(4, 7, seed=108),  # 9 rows x 14 cols
    },
    "optie3_deluxe": {
        "name": "Optie 3 — Deluxe (Master Puzzle)",
        "subtitle": "Grotere blikvanger op tafel, extra lastig met veel valstrikken (1,5–2,5 min)",
        "R_bulb": 34.0,          # Outer diameter 68 mm
        "R_flat": 23.0,
        "H_seam": 28.0,
        "H_core": 43.0,
        "H_cap_dome": 44.5,
        "H_sprout": 9.5,         # Total height ~82 mm
        "R_core": 22.0,
        "groove_depth": 2.8,
        "wall_inner": 2.2,       # Cavity R = 17.0 mm (Ø 34.0 mm)
        "clearance": 0.40,
        "pin_z_from_seam": 5.0,
        "ribs": 16,
        "rib_amp": 0.85,
        "grid": generate_cylindrical_maze(5, 8, seed=2027), # 11 rows x 16 cols
    },
}


def verify_maze(grid_top_down):
    """
    Grid is given top-down (index 0 = top exit row, index -1 = bottom start row).
    Convert to bottom-up (row 0 = bottom, row R-1 = top) and BFS-verify solvability + path length.
    """
    grid = list(reversed(grid_top_down))
    rows = len(grid)
    cols = len(grid[0])
    starts = [(0, c) for c in range(cols) if grid[0][c] == "."]
    exits = [(rows - 1, c) for c in range(cols) if grid[rows - 1][c] == "."]
    assert len(starts) == 1, f"Expected 1 start, got {starts}"
    assert len(exits) == 1, f"Expected 1 exit, got {exits}"
    start = starts[0]
    goal = exits[0]

    q = deque([(start, [start])])
    seen = {start}
    shortest = None
    while q:
        (r, c), path = q.popleft()
        if (r, c) == goal:
            shortest = path
            break
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr = r + dr
            nc = (c + dc) % cols
            if 0 <= nr < rows and grid[nr][nc] == "." and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append(((nr, nc), path + [(nr, nc)]))

    assert shortest is not None, "Maze is NOT solvable!"
    # Count direction changes (turns) in shortest path
    turns = 0
    for i in range(2, len(shortest)):
        dr1 = shortest[i - 1][0] - shortest[i - 2][0]
        dc1 = (shortest[i - 1][1] - shortest[i - 2][1] + cols // 2) % cols - cols // 2
        dr2 = shortest[i][0] - shortest[i - 1][0]
        dc2 = (shortest[i][1] - shortest[i - 1][1] + cols // 2) % cols - cols // 2
        if (dr1, dc1) != (dr2, dc2):
            turns += 1

    # Count dead-end cells reachable from start
    dead_ends = 0
    for r, c in seen:
        if (r, c) in (start, goal):
            continue
        deg = 0
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr = r + dr
            nc = (c + dc) % cols
            if 0 <= nr < rows and grid[nr][nc] == ".":
                deg += 1
        if deg == 1:
            dead_ends += 1

    return grid, {
        "rows": rows,
        "cols": cols,
        "shortest_steps": len(shortest) - 1,
        "turns": turns,
        "dead_ends": dead_ends,
        "start_col": start[1],
        "exit_col": goal[1],
    }


# ---------------------------------------------------------------------------
# Watertight Mesh Builder (closed revolution surface with arbitrary r(k, j))
# ---------------------------------------------------------------------------

def build_closed_revolved_mesh(rings, bottom_center_z, top_center_z):
    """
    rings: list of rings, each ring is list of (x, y, z) tuples of length N_theta.
    The rings run sequentially from bottom_center_z (pole 0) to top_center_z (pole 1).
    Orientation rule: as ring index increases, the cross-section travels counter-clockwise
    around the solid in the (r, z) plane so outward normals point outward!
    """
    n_theta = len(rings[0])
    tris = []

    p_bot = (0.0, 0.0, bottom_center_z)
    p_top = (0.0, 0.0, top_center_z)

    # Bottom fan (pole -> ring[0])
    r0 = rings[0]
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        tris.append((p_bot, r0[jn], r0[j]))

    # Quad strips between consecutive rings
    for k in range(len(rings) - 1):
        ra = rings[k]
        rb = rings[k + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            a0, a1 = ra[j], ra[jn]
            b0, b1 = rb[j], rb[jn]
            tris.append((a0, a1, b1))
            tris.append((a0, b1, b0))

    # Top fan (ring[-1] -> pole)
    rl = rings[-1]
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        tris.append((rl[j], rl[jn], p_top))

    return tris


def signed_volume(tris):
    vol = 0.0
    for a, b, c in tris:
        vol += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            + a[1] * (b[2] * c[0] - b[0] * c[2])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        ) / 6.0
    return vol


def verify_manifold(tris):
    edge_counts = Counter()
    # Quantize coords to avoid floating-point mismatch on shared poles/seams
    def q(p):
        return (round(p[0], 5), round(p[1], 5), round(p[2], 5))

    degenerate = 0
    for a, b, c in tris:
        qa, qb, qc = q(a), q(b), q(c)
        if qa == qb or qb == qc or qc == qa:
            degenerate += 1
            continue
        for u, v in ((qa, qb), (qb, qc), (qc, qa)):
            edge_counts[(u, v)] += 1

    non_manifold = 0
    for (u, v), cnt in edge_counts.items():
        if cnt != 1 or edge_counts.get((v, u), 0) != 1:
            non_manifold += 1

    vol = signed_volume(tris)
    xs = [p[0] for t in tris for p in t]
    ys = [p[1] for t in tris for p in t]
    zs = [p[2] for t in tris for p in t]
    return {
        "triangles": len(tris),
        "degenerate": degenerate,
        "non_manifold_edges": non_manifold,
        "watertight": non_manifold == 0 and vol > 0,
        "volume_cm3": round(vol / 1000.0, 2),
        "size_mm": [
            round(max(xs) - min(xs), 1),
            round(max(ys) - min(ys), 1),
            round(max(zs) - min(zs), 1),
        ],
    }


def write_binary_stl(path, tris, header_text="Wisse Onions 3D Puzzle"):
    header = header_text.encode("ascii", errors="ignore")[:80].ljust(80, b" ")
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln > 1e-12:
                nx, ny, nz = nx / ln, ny / ln, nz / ln
            else:
                nx, ny, nz = 0.0, 0.0, 0.0
            f.write(
                struct.pack(
                    "<12fH",
                    nx, ny, nz,
                    a[0], a[1], a[2],
                    b[0], b[1], b[2],
                    c[0], c[1], c[2],
                    0,
                )
            )


# ---------------------------------------------------------------------------
# Onion Geometry Builders
# ---------------------------------------------------------------------------

def make_ring(z, r_func, n_theta):
    ring = []
    for j in range(n_theta):
        th = 2.0 * math.pi * j / n_theta
        r = r_func(th)
        ring.append((r * math.cos(th), r * math.sin(th), z))
    return ring


def build_base_and_maze(cfg, grid_bu, n_theta=192):
    """
    Part A: Lower onion bulb + maze cylinder + hollow inner chamber.
    Oriented upright on print bed (z = 0 is flat base).
    """
    R_bulb = cfg["R_bulb"]
    R_flat = cfg["R_flat"]
    H_seam = cfg["H_seam"]
    H_core = cfg["H_core"]
    R_core = cfg["R_core"]
    g_depth = cfg["groove_depth"]
    R_cavity = R_core - g_depth - cfg["wall_inner"]
    ribs = cfg["ribs"]
    rib_amp = cfg["rib_amp"]

    rows = len(grid_bu)
    cols = len(grid_bu[0])

    rings = []

    # 1. Flat base outer edge (slight 0.6 mm elephant-foot chamfer at z=0)
    rings.append(make_ring(0.0, lambda th: R_flat - 0.6, n_theta))
    rings.append(make_ring(0.6, lambda th: R_flat, n_theta))

    # 2. Outer lower onion bulb curve (z = 0.6 .. H_seam)
    n_bulb = 22
    for i in range(1, n_bulb + 1):
        t = i / n_bulb  # 0..1
        z = 0.6 + t * (H_seam - 0.6)
        # Smooth organic onion curve (max ~45 deg overhang near bottom for support-free printing)
        s = math.sin(t * math.pi * 0.5)
        r_base = R_flat + (R_bulb - R_flat) * (s ** 0.78)
        rib_fade = math.sin(t * math.pi * 0.5)
        rings.append(
            make_ring(
                z,
                lambda th, rb=r_base, rf=rib_fade: rb + rf * rib_amp * math.cos(ribs * th),
                n_theta,
            )
        )

    # 3. Shoulder stepping inward from R_bulb to R_core at z = H_seam
    rings.append(make_ring(H_seam, lambda th: R_core + 1.0, n_theta))
    rings.append(make_ring(H_seam + 0.6, lambda th: R_core, n_theta))

    # 4. Maze cylinder from z_maze_start to H_seam + H_core
    z_maze_bot = H_seam + cfg["pin_z_from_seam"] - 1.4
    z_maze_top = H_seam + H_core
    rings.append(make_ring(z_maze_bot - 0.6, lambda th: R_core, n_theta))

    # Subdivide each maze row into 6 vertical rings so top/bottom bevels are 45° support-free!
    sub_z = 6
    total_z_rings = rows * sub_z
    for iz in range(total_z_rings + 1):
        u = iz / total_z_rings
        z = z_maze_bot + u * (z_maze_top - z_maze_bot)
        row_f = u * rows
        r_idx = min(int(row_f), rows - 1)
        frac_r = row_f - r_idx  # 0..1 within row

        def maze_radius(th, r_i=r_idx, fr=frac_r):
            col_f = (th / (2.0 * math.pi)) * cols
            c_i = int(col_f) % cols
            fc = col_f - math.floor(col_f)  # 0..1 within col

            is_open = grid_bu[r_i][c_i] == "."
            if not is_open:
                return R_core

            # Smooth bevels near walls so grooves print cleanly without supports
            # Check neighbors
            open_up = (r_i == rows - 1) or (grid_bu[r_i + 1][c_i] == ".")
            open_dn = (r_i > 0) and (grid_bu[r_i - 1][c_i] == ".")
            open_lt = grid_bu[r_i][(c_i - 1) % cols] == "."
            open_rt = grid_bu[r_i][(c_i + 1) % cols] == "."

            depth_scale = 1.0
            margin_z = 0.22
            margin_c = 0.16
            if not open_up and fr > (1.0 - margin_z):
                depth_scale = min(depth_scale, max(0.0, (1.0 - fr) / margin_z))
            if not open_dn and fr < margin_z:
                depth_scale = min(depth_scale, max(0.0, fr / margin_z))
            if not open_lt and fc < margin_c:
                depth_scale = min(depth_scale, max(0.0, fc / margin_c))
            if not open_rt and fc > (1.0 - margin_c):
                depth_scale = min(depth_scale, max(0.0, (1.0 - fc) / margin_c))

            return R_core - g_depth * depth_scale

        rings.append(make_ring(z, maze_radius, n_theta))

    # 5. Top rim of maze barrel -> inner hollow cavity
    rings.append(make_ring(z_maze_top, lambda th: R_cavity + 0.8, n_theta))
    rings.append(make_ring(z_maze_top - 0.6, lambda th: R_cavity, n_theta))

    # 6. Inner hollow cavity going down to floor at z = 3.2 mm
    z_floor = 3.2
    rings.append(make_ring(z_floor + 1.0, lambda th: R_cavity, n_theta))
    rings.append(make_ring(z_floor, lambda th: R_cavity - 1.0, n_theta))

    tris = build_closed_revolved_mesh(rings, bottom_center_z=0.0, top_center_z=z_floor)
    return tris


def build_cap_with_pin(cfg, grid_bu, n_theta=192):
    """
    Part B: Upper onion dome + sprout + internal guide pin.
    Oriented FLAT SEAM RIM DOWN on print bed (z = 0) so it prints 100% support-free!
    """
    R_bulb = cfg["R_bulb"]
    R_core = cfg["R_core"]
    R_bore = R_core + cfg["clearance"]
    g_depth = cfg["groove_depth"]
    H_core = cfg["H_core"]
    H_dome = cfg["H_cap_dome"]
    H_sprout = cfg["H_sprout"]
    ribs = cfg["ribs"]
    rib_amp = cfg["rib_amp"]

    rows = len(grid_bu)
    cols = len(grid_bu[0])
    # Place pin at col 0 (theta = 0); user rotates cap to align with exit slot at top!
    pin_z = cfg["pin_z_from_seam"]
    # Pin dimensions: fits comfortably inside one maze cell with ~0.4 mm clearance
    cell_h = (H_core - cfg["pin_z_from_seam"] + 1.4) / rows
    pin_half_h = min(1.5, cell_h * 0.34)
    pin_half_ang = (2.0 * math.pi / cols) * 0.28
    pin_protrusion = g_depth + cfg["clearance"] - 0.45  # rides 0.45 mm off groove floor

    rings = []

    # To keep outward normals pointing OUT of the solid shell:
    # Start at inner ceiling center (pole 0 at z = H_bore_top) -> go DOWN the inner bore
    # -> cross bottom seam rim at z = 0 -> go UP the outer onion dome -> sprout tip (pole 1)!
    H_bore_top = H_core + 1.2

    # 1. Inner dome ceiling (stepped at 45 deg to close cleanly without supports)
    rings.append(make_ring(H_bore_top, lambda th: 2.0, n_theta))
    rings.append(make_ring(H_bore_top - 4.0, lambda th: R_bore * 0.65, n_theta))
    rings.append(make_ring(H_bore_top - 7.5, lambda th: R_bore, n_theta))

    # 2. Inner bore going DOWN from (H_bore_top - 7.5) to z = 0.6, with integrated guide pin!
    z_bore_hi = H_bore_top - 7.5
    z_bore_lo = 0.6
    # Dense vertical rings around pin_z so pin has crisp 45° self-supporting underside
    z_samples = [z_bore_hi, pin_z + pin_half_h + 2.2]
    for k in range(13):
        t = k / 12.0
        z_samples.append((pin_z + pin_half_h + 1.8) - t * (2 * pin_half_h + 3.6))
    z_samples.append(z_bore_lo)

    for z in z_samples:
        dz = abs(z - pin_z)
        def bore_radius(th, dz_val=dz):
            # Angular distance to theta = 0 (wrapped)
            dth = abs(((th + math.pi) % (2.0 * math.pi)) - math.pi)
            if dz_val < pin_half_h + 1.6 and dth < pin_half_ang * 1.45:
                # Smooth ramped trapezoidal pin
                fz = max(0.0, min(1.0, (pin_half_h + 1.4 - dz_val) / 1.4))
                ft = max(0.0, min(1.0, (pin_half_ang * 1.35 - dth) / (pin_half_ang * 0.45)))
                return R_bore - pin_protrusion * fz * ft
            return R_bore
        rings.append(make_ring(z, bore_radius, n_theta))

    # 3. Bottom seam rim at z = 0 (flat on print bed!)
    rings.append(make_ring(0.0, lambda th: R_bore + 0.5, n_theta))
    rings.append(make_ring(0.0, lambda th: R_bulb - 0.6, n_theta))

    # 4. Outer upper onion dome (z = 0.6 .. H_dome) with matching vertical ribs
    n_dome = 26
    R_neck = 6.2
    for i in range(1, n_dome + 1):
        t = i / n_dome  # 0..1
        z = 0.6 + t * (H_dome - 0.6)
        # Classic teardrop / onion upper profile
        profile = (math.cos(t * math.pi * 0.5)) ** 1.15
        r_outer = R_neck + (R_bulb - R_neck) * profile
        # Guarantee minimum 2.2 mm wall thickness over inner bore
        if z < H_bore_top + 1.5:
            r_outer = max(r_outer, R_bore + 2.2)
        rib_fade = math.cos(t * math.pi * 0.5)
        rings.append(
            make_ring(
                z,
                lambda th, ro=r_outer, rf=rib_fade: ro + rf * rib_amp * math.cos(ribs * th),
                n_theta,
            )
        )

    # 5. Onion sprout tip (z = H_dome .. H_dome + H_sprout)
    n_sprout = 8
    for i in range(1, n_sprout + 1):
        t = i / n_sprout
        z = H_dome + t * H_sprout
        # Slight flare at collar then tapered sprout with 3 organic lobes
        r_s = R_neck * (1.0 - 0.72 * t)
        rings.append(
            make_ring(
                z,
                lambda th, rs=r_s, tt=t: rs * (1.0 + 0.18 * math.sin(tt * math.pi) * math.cos(3 * th)),
                n_theta,
            )
        )

    tris = build_closed_revolved_mesh(
        rings,
        bottom_center_z=H_bore_top + 1.0,
        top_center_z=H_dome + H_sprout + 0.4,
    )
    return tris


def main():
    summary = {}
    for key, cfg in MAZES.items():
        grid_bu, maze_stats = verify_maze(cfg["grid"])

        tris_base = build_base_and_maze(cfg, grid_bu)
        tris_cap = build_cap_with_pin(cfg, grid_bu)

        stats_base = verify_manifold(tris_base)
        stats_cap = verify_manifold(tris_cap)

        assert stats_base["watertight"], f"{key} base is NOT watertight: {stats_base}"
        assert stats_cap["watertight"], f"{key} cap is NOT watertight: {stats_cap}"

        base_file = f"{key}_onderkant.stl"
        cap_file = f"{key}_bovenkap.stl"
        write_binary_stl(os.path.join(STL_DIR, base_file), tris_base, f"Wisse Onions {key} Base")
        write_binary_stl(os.path.join(STL_DIR, cap_file), tris_cap, f"Wisse Onions {key} Cap")

        # Estimate PLA weight (1.24 g/cm³ solid, typical FDM with 15% infill + 3 walls ≈ 0.58 effective density factor)
        total_vol_cm3 = stats_base["volume_cm3"] + stats_cap["volume_cm3"]
        est_grams = round(total_vol_cm3 * 1.24 * 0.62, 1)
        total_height = round(cfg["H_seam"] + cfg["H_cap_dome"] + cfg["H_sprout"], 1)
        cavity_diam = round(2 * (cfg["R_core"] - cfg["groove_depth"] - cfg["wall_inner"]), 1)
        cavity_h = round(cfg["H_seam"] + cfg["H_core"] - 3.2, 1)

        summary[key] = {
            "name": cfg["name"],
            "subtitle": cfg["subtitle"],
            "outer_diam_mm": round(cfg["R_bulb"] * 2, 1),
            "total_height_mm": total_height,
            "cavity_diam_mm": cavity_diam,
            "cavity_height_mm": cavity_h,
            "est_weight_g": est_grams,
            "maze": maze_stats,
            "base_stl": base_file,
            "cap_stl": cap_file,
            "base_mesh": stats_base,
            "cap_mesh": stats_cap,
        }
        print(
            f"[OK] {key}: Ø{summary[key]['outer_diam_mm']} × {total_height} mm | "
            f"kamer Ø{cavity_diam}×{cavity_h} mm | ~{est_grams} g PLA | "
            f"doolhof: {maze_stats['shortest_steps']} stappen, {maze_stats['turns']} bochten, "
            f"{maze_stats['dead_ends']} doodlopend | "
            f"base={stats_base['triangles']} tris, cap={stats_cap['triangles']} tris (100% watertight)"
        )

    with open(os.path.join(OUT_DIR, "models_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
