# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Procedural oak for the cheek visuals: growth rings around a pith axis that runs front to back (y), as in a
flat-sawn board with the grain front to back (decision 234).

Used by cheeks.py to paint the texture image that FreeCAD lays over each cheek. render_blender.py builds the
same recipe from shader nodes (ring spacing, colours and the pith offsets below are shared by both).
Only numpy is needed; units are mm, axes as in cheeks.py (x across the unit, y front to back, z up).
"""
import numpy as np

RING = 1.7                  # mean ring spacing, mm (slow-grown European oak, about 1-3 mm)
LATE = (0.45, 0.32, 0.20)   # latewood, oiled European oak, darkened (sRGB, 0..1)
EARLY = (0.33, 0.22, 0.13)  # earlywood: the narrow band of open pores
PORE = (0.14, 0.09, 0.05)   # pore lines
PORE_F = (3.2, 0.09)        # pore noise frequency across and along the grain, 1/mm: fine dashes
WARP = (10.0, 0.012, 0.008)  # ring warp: amplitude mm, frequency across / along the grain: cathedral arches
WIDTH = (1.4, 0.04, 0.012)   # ring width variation: amplitude in rings, frequency across / along
EARLY_AT, EARLY_W = 0.12, 0.15   # earlywood band: centre and half width, as fractions of a ring
# pith axis of each blank, mm (x, z at y = 0) and its slope along y (grain runout): far outside the board, so the
# outer faces show flat-sawn grain with a few cathedral arcs; x counts from the cheek's own inside face
PITH = {"left": (-70.0, -30.0, 0.05, 0.02), "right": (75.0, -38.0, -0.045, 0.018)}


def _hash(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 144665) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise3(x, y, z, seed=0):
    """Smooth value noise in 0..1."""
    x0, y0, z0 = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - x0, y - y0, z - z0
    fx, fy, fz = [f * f * (3 - 2 * f) for f in (fx, fy, fz)]
    x0, y0, z0 = x0.astype(np.int64), y0.astype(np.int64), z0.astype(np.int64)
    acc = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                acc = acc + w * _hash(x0 + dx, y0 + dy, z0 + dz, seed)
    return acc


def fbm(x, y, z, octaves=4, seed=0):
    s, a, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        f = 2.0 ** o
        s = s + a * noise3(x * f, y * f, z * f, seed + o)
        tot += a
        a *= 0.5
    return s / tot


def oak(x, y, z, side="left"):
    """RGB (…, 3) in 0..1 at points (mm)."""
    px, pz, rx, rz = PITH[side]
    seed = 7 if side == "left" else 19
    dx = x - (px + rx * y)
    dz = z - (pz + rz * y)
    d = np.sqrt(dx * dx + dz * dz)
    # ring distortion: slow along the grain, quicker across it
    d = d + WARP[0] * (fbm(x * WARP[1], y * WARP[2], z * WARP[1], 3, seed) - 0.5)
    r = d / RING
    r = r + WIDTH[0] * (fbm(x * WIDTH[1], y * WIDTH[2], z * WIDTH[1], 2, seed + 5) - 0.5)   # uneven ring widths
    t = r - np.floor(r)
    early = np.clip(1.0 - np.abs(t - EARLY_AT) / EARLY_W, 0, 1) ** 0.8   # earlywood band, soft edges
    pores = fbm(x * PORE_F[0], y * PORE_F[1], z * PORE_F[0], 2, seed + 11)                     # short pore dashes along y
    pores = np.clip((pores - 0.52) * 3.5, 0, 1) * (0.3 + 0.7 * early)
    tone = 0.86 + 0.26 * fbm(x * 0.01, y * 0.003, z * 0.01, 2, seed + 23)     # board-scale tone
    late, earl, pore = (np.array(c) for c in (LATE, EARLY, PORE))
    col = late + (earl - late) * early[..., None]
    col = col + (pore - col) * (0.7 * pores[..., None])
    return np.clip(col * tone[..., None], 0, 1)


def side_image(path, y0, y1, z0, z1, x, side, width=4096):
    """Write the cheek's side plane (y across, z up, at depth x) as a PNG for FreeCAD's texture.

    Coin stretches the image over the shape's bounding box, s along its longest side (y) and t along the second
    (z), so the image covers exactly y0..y1 by z0..z1; its pixels are square on the part."""
    from PIL import Image
    h = max(64, int(round(width * (z1 - z0) / (y1 - y0))))
    ys = np.linspace(y0, y1, width)
    zs = np.linspace(z1, z0, h)              # image rows top to bottom
    Y, Z = np.meshgrid(ys, zs)
    rgb = oak(np.full_like(Y, x), Y, Z, side)
    Image.fromarray((rgb * 255).astype(np.uint8)).save(path)
    return path
