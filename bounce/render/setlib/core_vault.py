"""core_vault: the secret vault under the town hall (saved set; metadata in core_vault.json).

A dark stone hall whose walls are full of shelves with glowing magic cores in glass, a stone staircase along the back
(x 11 -> 1, y -10.5, 8 studs high; walk down it with a 4th place value of -8 and the verb "sink" to 0). Actors stand
around the origin. Built for "The Secret LEVEL", part 2.
"""
import random

import proplib
from sets import Batch, cutaway, emit_mat, mat, plane

COL = ("#38c6ff", "#38c6ff", "#38c6ff", "#4fe08a", "#a66bff", "#38c6ff", "#7fd8ff")


def _shelves(name, axis, fixed, a0, a1, face, z1=19.0, skip=None):
    """A wall of cores in glass jars along "x" or "y"."""
    r = random.Random(len(name) + int(a0 * 3))
    B = Batch(name)
    wood, cap = mat("cv_shelf", "#333c50", 0.6), mat("cv_cap", "#6d7a92", 0.35)
    cores = [emit_mat("cv_core%d" % i, c, 3.0) for i, c in enumerate(COL)]
    plate = mat("cv_plate", "#f2c14e", 0.35)

    def bx(a, d, z, wa, wd, h, m):
        if axis == "x":
            B.box((a, fixed + face * d, z), (wa, wd, h), m)
        else:
            B.box((fixed + face * d, a, z), (wd, wa, h), m)
    L, mid = a1 - a0, (a0 + a1) / 2
    bx(mid, -0.3, 10.5, L, 0.6, 21, mat("cv_wall", "#232a3a", 0.9))
    z = 0.9
    while z < z1:
        bx(mid, 0.8, z, L, 1.6, 0.22, wood)
        a = a0 + 0.9
        while a < a1 - 0.6:
            if not (skip and skip(a, z)):
                m = cores[r.randrange(len(cores))]
                bx(a, 0.85, z + 0.2, 1.0, 1.0, 0.18, cap)
                bx(a, 0.85, z + 1.75, 1.0, 1.0, 0.16, cap)
                bx(a, 0.85, z + 0.95, 0.34, 0.34, 1.05, m)
                bx(a, 0.85, z + 0.95, 0.56, 0.56, 0.55, m)
                bx(a, 1.62, z + 0.02, 0.8, 0.06, 0.3, plate)
            a += 1.55
        z += 2.35
    a = a0
    while a <= a1 + 0.1:
        bx(a, 0.8, 10, 0.3, 1.7, 20, wood)
        a += (a1 - a0) / 4
    return B


def build(rng, lk):
    plane("cv_floor", -80, -80, 80, 80, 0.0, mat("cv_floor", "#2c3447", 0.35))
    G = Batch("cv_tiles")
    t = mat("cv_tile", "#38425a", 0.4)
    for i in range(-5, 6):
        for j in range(-5, 5):
            if (i + j) % 2 == 0:
                G.box((i * 2.6, j * 2.6, 0.01), (2.5, 2.5, 0.02), t)
    G.build()
    _shelves("cv_back", "x", -15.0, -13, 13, 1).build()
    cutaway(_shelves("cv_l", "y", 13.0, -15, 12, -1).build(), (13.0, 0, 0), (-1, 0, 0))
    cutaway(_shelves("cv_r", "y", -13.0, -15, 12, 1).build(), (-13.0, 0, 0), (1, 0, 0))
    W = Batch("cv_stairs")
    st, st2 = mat("cv_stone", "#5b667f", 0.85), mat("cv_stone2", "#75819c", 0.85)
    for i in range(10):
        h = 8.0 - i * 0.8
        x = 11.5 - i * 1.05
        W.box((x, -10.5, h / 2), (1.05, 3.6, h), st)
        W.box((x, -10.5, h + 0.03), (1.1, 3.7, 0.12), st2)
    W.build()
    C = Batch("cv_ceiling")
    C.box((0, 0, 21.2), (80, 80, 0.4), mat("cv_ceil", "#151a26", 0.9))
    cutaway(C.build(shadows=False), (0, 0, 21), (0, 0, -1))
    k = proplib.Kit("cv_lights")
    proplib._light(k, (0, -6, 9.0), "#4fc8ff", 700.0, 2.0)
    proplib._light(k, (-7, 5, 7.0), "#7fd0ff", 500.0, 2.0)
    proplib._light(k, (6, 8, 8.0), "#dfe9ff", 700.0, 2.5)
