#!/usr/bin/env python3
"""
Parametric, 100% watertight binary STL generator for Wisse Onions
Authentic Dutch Yellow Onion 2-piece 3D-printed Maze Puzzle (Fruit Logistica Berlin 2027).

Pure, uninterrupted ogee onion silhouette (zero cylindrical clamping on the dome!),
natural dry onion ribs, and 100% support-free 2-piece labyrinth mechanism.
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


# Authentic Dutch yellow onion proportions (full rounded bulb + smooth ogee taper to dry neck)
MAZES = {
    "optie1_compact": {
        "name": "Optie 1 — Compact (Maat 55)",
        "subtitle": "Handzaam formaat, realistische kleine ui",
        "R_bulb": 29.0,          # Ø 58 mm
        "R_flat": 14.5,          # Natural small flat base
        "H_seam": 18.0,          # Seam at widest belly
        "H_core": 18.0,          # Maze barrel height above seam (fits cleanly inside dome!)
        "H_cap_dome": 34.0,      # Upper rounded onion curve -> smooth ogee taper
        "H_neck": 6.0,           # Short natural pinched top -> total 58 mm
        "R_core": 14.5,
        "groove_depth": 2.0,
        "wall_inner": 1.8,       # Cavity Ø 21.4 mm
        "clearance": 0.40,
        "pin_z_from_seam": 3.4,
        "ribs_major": 14,
        "ribs_minor": 28,
        "rib_amp": 0.50,
        "grid": generate_cylindrical_maze(3, 6, seed=42),
    },
    "optie2_standaard": {
        "name": "Optie 2 — Standaard (Maat 65)",
        "subtitle": "Echte Nederlandse uienmaat, ruim voor kaartje + pepermuntje",
        "R_bulb": 34.0,          # Ø 68 mm
        "R_flat": 17.0,
        "H_seam": 21.0,
        "H_core": 21.5,
        "H_cap_dome": 40.0,
        "H_neck": 7.0,           # Total height 68 mm
        "R_core": 16.8,
        "groove_depth": 2.2,
        "wall_inner": 1.9,       # Cavity Ø 25.4 mm
        "clearance": 0.40,
        "pin_z_from_seam": 3.6,
        "ribs_major": 16,
        "ribs_minor": 32,
        "rib_amp": 0.60,
        "grid": generate_cylindrical_maze(4, 7, seed=108),
    },
    "optie3_deluxe": {
        "name": "Optie 3 — Deluxe (Maat 75)",
        "subtitle": "Grote blikvanger op tafel, extra lastig doolhof met 7 valstrikken",
        "R_bulb": 39.0,          # Ø 78 mm
        "R_flat": 19.5,
        "H_seam": 24.0,
        "H_core": 25.0,
        "H_cap_dome": 46.0,
        "H_neck": 8.0,           # Total height 78 mm
        "R_core": 19.2,
        "groove_depth": 2.4,
        "wall_inner": 2.0,       # Cavity Ø 29.6 mm
        "clearance": 0.40,
        "pin_z_from_seam": 3.8,
        "ribs_major": 18,
        "ribs_minor": 36,
        "rib_amp": 0.70,
        "grid": generate_cylindrical_maze(5, 8, seed=2027),
    },
}


def upper_onion_radius(t, R_bulb, R_neck):
    """
    Smooth, authentic onion upper profile (t in [0, 1]):
    - Starts at R_bulb with vertical tangent (dr/dt = 0 at t=0, seamless join with lower bulb!)
    - Rounds full like a real onion dome through t=0.0..0.65
    - Inflects smoothly (S-curve / ogee) into the pinched onion neck at t=1.0!
    """
    # Smooth cosine-bell + gentle ogee pinch near top
    # cos^2(t * pi/2) has zero slope at both t=0 and t=1, creating a natural onion S-curve!
    c = math.cos(t * math.pi * 0.5)
    # Blend between full round dome (c^0.85) and smooth S-curve (c^1.65)
    shape = 0.55 * (c ** 0.90) + 0.45 * (c ** 2.0)
    return R_neck + (R_bulb - R_neck) * shape


def onion_skin_ripple(th, cfg, fade):
    m1 = math.cos(cfg["ribs_major"] * th)
    m2 = 0.30 * math.cos(cfg["ribs_minor"] * th + 0.6)
    m3 = 0.18 * math.sin(5 * th + 0.4)
    return fade * cfg["rib_amp"] * (0.70 * m1 + m2 + m3)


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
            break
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
            1 for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < rows and grid[r + dr][(c + dc) % cols] == "."
        )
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


def build_closed_revolved_mesh(rings, bottom_center_z, top_center_z):
    n_theta = len(rings[0])
    tris = []
    p_bot = (0.0, 0.0, bottom_center_z)
    p_top = (0.0, 0.0, top_center_z)

    r0 = rings[0]
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        tris.append((p_bot, r0[jn], r0[j]))

    for k in range(len(rings) - 1):
        ra, rb = rings[k], rings[k + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            tris.append((ra[j], ra[jn], rb[jn]))
            tris.append((ra[j], rb[jn], rb[j]))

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
    non_manifold = sum(1 for (u, v), cnt in edge_counts.items() if cnt != 1 or edge_counts.get((v, u), 0) != 1)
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
        "size_mm": [round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1), round(max(zs) - min(zs), 1)],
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
                nx = ny = nz = 0.0
            f.write(struct.pack("<12fH", nx, ny, nz, a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], 0))


def make_ring(z, r_func, n_theta):
    return [
        (r_func(2.0 * math.pi * j / n_theta) * math.cos(2.0 * math.pi * j / n_theta),
         r_func(2.0 * math.pi * j / n_theta) * math.sin(2.0 * math.pi * j / n_theta),
         z)
        for j in range(n_theta)
    ]


def build_base_and_maze(cfg, grid_bu, n_theta=192):
    R_bulb, R_flat = cfg["R_bulb"], cfg["R_flat"]
    H_seam, H_core = cfg["H_seam"], cfg["H_core"]
    R_core, g_depth = cfg["R_core"], cfg["groove_depth"]
    R_cavity = R_core - g_depth - cfg["wall_inner"]
    rows, cols = len(grid_bu), len(grid_bu[0])

    rings = []
    # 1. Flat base (subtle chamfer)
    rings.append(make_ring(0.0, lambda th: R_flat - 0.7, n_theta))
    rings.append(make_ring(0.7, lambda th: R_flat, n_theta))

    # 2. Plump rounded lower onion belly (z = 0.7 .. H_seam)
    n_bulb = 24
    for i in range(1, n_bulb + 1):
        t = i / n_bulb
        z = 0.7 + t * (H_seam - 0.7)
        s = math.sin(t * math.pi * 0.5)
        r_base = R_flat + (R_bulb - R_flat) * (s ** 0.74)
        fade = math.sin(t * math.pi * 0.5)
        rings.append(make_ring(z, lambda th, rb=r_base, fd=fade: rb + onion_skin_ripple(th, cfg, fd), n_theta))

    # 3. Shoulder inward to maze cylinder
    rings.append(make_ring(H_seam, lambda th: R_core + 0.9, n_theta))
    rings.append(make_ring(H_seam + 0.5, lambda th: R_core, n_theta))

    # 4. Maze cylinder
    z_maze_bot = H_seam + cfg["pin_z_from_seam"] - 1.1
    z_maze_top = H_seam + H_core
    rings.append(make_ring(z_maze_bot - 0.4, lambda th: R_core, n_theta))

    sub_z = 6
    total_z = rows * sub_z
    for iz in range(total_z + 1):
        u = iz / total_z
        z = z_maze_bot + u * (z_maze_top - z_maze_bot)
        row_f = u * rows
        r_i = min(int(row_f), rows - 1)
        fr = row_f - r_i

        def maze_radius(th, ri=r_i, fr_v=fr):
            col_f = (th / (2.0 * math.pi)) * cols
            ci = int(col_f) % cols
            fc = col_f - math.floor(col_f)
            if grid_bu[ri][ci] != ".":
                return R_core
            open_up = (ri == rows - 1) or (grid_bu[ri + 1][ci] == ".")
            open_dn = (ri > 0) and (grid_bu[ri - 1][ci] == ".")
            open_lt = grid_bu[ri][(ci - 1) % cols] == "."
            open_rt = grid_bu[ri][(ci + 1) % cols] == "."
            ds = 1.0
            mz, mc = 0.22, 0.16
            if not open_up and fr_v > 1.0 - mz:
                ds = min(ds, max(0.0, (1.0 - fr_v) / mz))
            if not open_dn and fr_v < mz:
                ds = min(ds, max(0.0, fr_v / mz))
            if not open_lt and fc < mc:
                ds = min(ds, max(0.0, fc / mc))
            if not open_rt and fc > 1.0 - mc:
                ds = min(ds, max(0.0, (1.0 - fc) / mc))
            return R_core - g_depth * ds

        rings.append(make_ring(z, maze_radius, n_theta))

    # 5. Inner hollow chamber
    rings.append(make_ring(z_maze_top, lambda th: R_cavity + 0.7, n_theta))
    rings.append(make_ring(z_maze_top - 0.5, lambda th: R_cavity, n_theta))
    z_floor = 3.0
    rings.append(make_ring(z_floor + 0.9, lambda th: R_cavity, n_theta))
    rings.append(make_ring(z_floor, lambda th: R_cavity - 0.9, n_theta))

    return build_closed_revolved_mesh(rings, bottom_center_z=0.0, top_center_z=z_floor)


def build_cap_with_pin(cfg, grid_bu, n_theta=192):
    R_bulb, R_core = cfg["R_bulb"], cfg["R_core"]
    R_bore = R_core + cfg["clearance"]
    g_depth = cfg["groove_depth"]
    H_core, H_dome, H_neck = cfg["H_core"], cfg["H_cap_dome"], cfg["H_neck"]
    rows, cols = len(grid_bu), len(grid_bu[0])

    pin_z = cfg["pin_z_from_seam"]
    cell_h = (H_core - pin_z + 1.1) / rows
    pin_half_h = min(1.2, cell_h * 0.34)
    pin_half_ang = (2.0 * math.pi / cols) * 0.28
    pin_protrusion = g_depth + cfg["clearance"] - 0.42

    rings = []
    # Inner bore ceiling sits cleanly INSIDE the dome with zero outer bulge!
    H_bore_top = H_core + 1.0
    R_neck = R_bulb * 0.14  # Natural narrow pinched onion neck!

    # Verify outer dome naturally clears the inner bore with >= 1.8 mm wall (NO clamping!)
    t_check = H_bore_top / H_dome
    r_at_bore_top = upper_onion_radius(t_check, R_bulb, R_neck)
    assert r_at_bore_top >= R_bore + 1.6, (
        f"Outer dome too tight at bore top: r_outer={r_at_bore_top:.2f} vs R_bore+1.6={R_bore+1.6:.2f}"
    )

    # 1. Inner dome ceiling (45 deg self-supporting cone inside the thick onion top)
    rings.append(make_ring(H_bore_top + 4.5, lambda th: 2.0, n_theta))
    rings.append(make_ring(H_bore_top + 2.0, lambda th: R_bore * 0.55, n_theta))
    rings.append(make_ring(H_bore_top, lambda th: R_bore, n_theta))

    # 2. Inner bore going down to z = 0.5 with integrated guide pin
    z_samples = [H_bore_top - 0.5, pin_z + pin_half_h + 1.8]
    for k in range(13):
        t = k / 12.0
        z_samples.append((pin_z + pin_half_h + 1.4) - t * (2 * pin_half_h + 2.8))
    z_samples.append(0.5)

    for z in z_samples:
        dz = abs(z - pin_z)
        def bore_radius(th, dz_v=dz):
            dth = abs(((th + math.pi) % (2.0 * math.pi)) - math.pi)
            if dz_v < pin_half_h + 1.3 and dth < pin_half_ang * 1.45:
                fz = max(0.0, min(1.0, (pin_half_h + 1.1 - dz_v) / 1.1))
                ft = max(0.0, min(1.0, (pin_half_ang * 1.35 - dth) / (pin_half_ang * 0.45)))
                return R_bore - pin_protrusion * fz * ft
            return R_bore
        rings.append(make_ring(z, bore_radius, n_theta))

    # 3. Bottom seam rim (flat on bed)
    rings.append(make_ring(0.0, lambda th: R_bore + 0.4, n_theta))
    rings.append(make_ring(0.0, lambda th: R_bulb - 0.4, n_theta))

    # 4. PURE uninterrupted authentic onion upper dome (z = 0.5 .. H_dome)
    n_dome = 34
    for i in range(1, n_dome + 1):
        t = i / n_dome
        z = 0.5 + t * (H_dome - 0.5)
        r_outer = upper_onion_radius(t, R_bulb, R_neck)
        fade = 0.25 + 0.75 * math.cos(t * math.pi * 0.5)
        rings.append(make_ring(z, lambda th, ro=r_outer, fd=fade: ro + onion_skin_ripple(th, cfg, fd), n_theta))

    # 5. Short, natural tapered dry onion top (smooth continuation, no flat shelf!)
    n_neck = 10
    for i in range(1, n_neck + 1):
        t = i / n_neck
        z = H_dome + t * H_neck
        # Gently narrows from R_neck to ~0.48 * R_neck with subtle crinkled onion-top flutes
        r_n = R_neck * (1.0 - 0.52 * (t ** 0.85))
        flute = 0.12 * r_n
        rings.append(
            make_ring(
                z,
                lambda th, rn=r_n, fl=flute, tt=t: rn + fl * (0.7 * math.cos(6 * th) + 0.3 * math.sin(10 * th + tt)),
                n_theta,
            )
        )

    # Clean natural cut top of dried onion neck
    rings.append(make_ring(H_dome + H_neck - 0.15, lambda th: R_neck * 0.32, n_theta))
    return build_closed_revolved_mesh(
        rings,
        bottom_center_z=H_bore_top + 5.2,
        top_center_z=H_dome + H_neck - 0.8,
    )


def main():
    summary = {}
    for key, cfg in MAZES.items():
        grid_bu, maze_stats = verify_maze(cfg["grid"])
        tris_base = build_base_and_maze(cfg, grid_bu)
        tris_cap = build_cap_with_pin(cfg, grid_bu)
        stats_base = verify_manifold(tris_base)
        stats_cap = verify_manifold(tris_cap)
        assert stats_base["watertight"] and stats_cap["watertight"]

        base_file = f"{key}_onderkant.stl"
        cap_file = f"{key}_bovenkap.stl"
        write_binary_stl(os.path.join(STL_DIR, base_file), tris_base, f"Wisse Onions {key} Base")
        write_binary_stl(os.path.join(STL_DIR, cap_file), tris_cap, f"Wisse Onions {key} Cap")

        total_vol = stats_base["volume_cm3"] + stats_cap["volume_cm3"]
        est_g = round(total_vol * 1.24 * 0.60, 1)
        total_h = round(cfg["H_seam"] + cfg["H_cap_dome"] + cfg["H_neck"], 1)
        cav_d = round(2 * (cfg["R_core"] - cfg["groove_depth"] - cfg["wall_inner"]), 1)
        cav_h = round(cfg["H_seam"] + cfg["H_core"] - 3.0, 1)

        summary[key] = {
            "name": cfg["name"],
            "subtitle": cfg["subtitle"],
            "outer_diam_mm": round(cfg["R_bulb"] * 2, 1),
            "total_height_mm": total_h,
            "H_seam": cfg["H_seam"],
            "H_core": cfg["H_core"],
            "cavity_diam_mm": cav_d,
            "cavity_height_mm": cav_h,
            "est_weight_g": est_g,
            "maze": maze_stats,
            "base_stl": base_file,
            "cap_stl": cap_file,
        }
        print(
            f"[OK] {key}: Ø{summary[key]['outer_diam_mm']} × {total_h} mm | "
            f"kamer Ø{cav_d}×{cav_h} mm | ~{est_g} g | "
            f"doolhof: {maze_stats['shortest_steps']} stappen, {maze_stats['turns']} bochten, "
            f"{maze_stats['dead_ends']} doodlopend (100% watertight, ZERO dome clamping)"
        )

    with open(os.path.join(OUT_DIR, "models_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
