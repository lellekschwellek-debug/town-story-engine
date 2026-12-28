"""Shared pieces for the forest sets (forest_camp, forest_edge), built for "99 nights": a ring of tall pines around a
dirt clearing, a path that leaves through a gap at -y, bushes, rocks, mushrooms and moon fills for the night looks."""
import math

import sets_school as K
import maze_kit as M
from sets import Batch, mat, plane, grass_mat, lowpoly_pine, _noise_mat


def fills(lk):
    """Soft moonlight from the camera side, so faces stay readable at night (look key "fills" scales it)."""
    if not lk.get("night"):
        return
    f = lk.get("fills", 1.0)
    M.fill_lights([(-9, 15, 9, 1700 * f), (9, 15, 9, 1700 * f), (0, 6, 10, 700 * f), (0, -10, 14, 700 * f)])


def ground():
    plane("forest_floor", -900, -900, 900, 900, 0.0, grass_mat("forest_grass"))


def dirt(B, x, y, r):
    B.cone((x, y, 0.0), r, r, 0.07, _noise_mat("forest_dirt", "#8a6a48", "#9c7b55", scale=22.0, rough=0.95,
                                               speck="#5d4630", bump=0.1), sides=30)


def pines(rng, n, ok, r0, r1, s=(2.2, 3.3), name="forest_pines", y0=0.0, gap=5.0):
    """n tall pines at random spots in a ring (around (0, y0)) where ok(x, y) is true, never closer than `gap`."""
    B = Batch(name)
    leaf = [mat("fpine%d" % i, c, 0.85) for i, c in enumerate(("#2f6b48", "#27593d", "#3b7d4c"))]
    trunk = mat("fpine_trunk", "#6b452b", 0.9)
    pts, tries = [], 0
    while len(pts) < n and tries < n * 40:
        tries += 1
        a, r = rng.uniform(0, 2 * math.pi), r0 + (r1 - r0) * rng.random() ** 1.3
        x, y = math.cos(a) * r, y0 + math.sin(a) * r
        if not ok(x, y) or any((x - p) ** 2 + (y - q) ** 2 < gap * gap for p, q in pts):
            continue
        pts.append((x, y))
        lowpoly_pine(B, x, y, rng.uniform(*s), rng.choice(leaf), trunk, rot=rng.uniform(0, 1))
    B.build()
    return pts


def undergrowth(rng, ok, n=60, r0=13.0, r1=48.0):
    B = Batch("forest_under")
    leaf = [mat("fbush%d" % i, c, 0.85) for i, c in enumerate(("#3f8f45", "#2f7a3e"))]
    rock, cap, stem = mat("frock", "#8d9196", 0.9), mat("fshroom", "#e23b3b", 0.6), mat("fstem", "#f6ead6", 0.8)
    for i in range(n):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(r0, r1)
        x, y = math.cos(a) * r, math.sin(a) * r
        if not ok(x, y):
            continue
        k = i % 5
        if k < 3:
            s = rng.uniform(0.8, 1.5)
            for (ox, oy, q) in ((0, 0, 1.0), (1.0, 0.3, 0.75), (-0.9, 0.2, 0.7)):
                B.cone((x + ox * s, y + oy * s, 0), 1.2 * s * q, 0.5 * s * q, 1.5 * s * q, rng.choice(leaf), 8, rng.random())
        elif k == 3:
            s = rng.uniform(0.7, 1.6)
            B.cone((x, y, 0), 1.1 * s, 0.6 * s, 0.9 * s, rock, 6, rng.random())
        else:
            for _ in range(3):
                px, py = x + rng.uniform(-1, 1), y + rng.uniform(-1, 1)
                B.cone((px, py, 0), 0.14, 0.12, 0.5, stem, 7)
                B.cone((px, py, 0.45), 0.42, 0.08, 0.36, cap, 9)
    B.build(shadows=False)
