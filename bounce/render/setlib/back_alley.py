"""back_alley: a narrow dark alley between two brick houses (saved set; metadata in back_alley.json).

Brick walls at x +-8 (cutaways), a brick back wall with a neon-lit door at y -13, bins, crates, pipes, puddles and dirt. Actors stand around the
origin. Default look shadow_dusk (evening); shadow_night works too. Built for "The Secret LEVEL".
"""
import proplib
from sets import Batch, asphalt_mat, cutaway, emit_mat, mat, plane


def _bricks(B, m2, along, fixed, a0, a1, h, face, step=1.0):
    """Rows of slightly raised bricks on a wall (along "x" or "y")."""
    r = 0
    z = 0.6
    while z < h:
        q = a0 + (1.3 if r % 2 else 0.0)
        while q < a1 - 2:
            if (int(q * 7) + r * 3) % 5 < 3:
                if along == "x":
                    B.box((q + 1.1, fixed + face * 0.06, z), (2.1, 0.12, 0.8), m2)
                else:
                    B.box((fixed + face * 0.06, q + 1.1, z), (0.12, 2.1, 0.8), m2)
            q += 2.6
        z += step
        r += 1


def build(rng, lk):
    plane("ba_ground", -120, -120, 120, 120, 0.0, asphalt_mat("ba_road"))
    b1, b2, dk = mat("ba_brick", "#7d4a3c", 0.9), mat("ba_brick2", "#94594a", 0.9), mat("ba_dark", "#2a2f3c", 0.7)
    H = 17.0
    W = Batch("ba_back")
    W.box((0, -13.5, H / 2), (17, 1.0, H), b1)
    _bricks(W, b2, "x", -13.0, -8, 8, H, 1)
    W.box((3.4, -12.9, 3.2), (3.8, 0.3, 6.4), dk)
    W.box((3.4, -12.7, 3.1), (3.2, 0.2, 5.9), mat("ba_door", "#3f5a4a", 0.6))
    W.box((3.4, -12.3, 7.4), (4.4, 1.4, 0.3), dk)
    W.box((3.4, -12.4, 7.0), (2.4, 0.3, 0.3), emit_mat("ba_neon", "#ffd08a", 5.0))
    W.box((-3.6, -12.9, 9.6), (3.2, 0.3, 3.4), emit_mat("ba_win", "#ffc974", 1.4))
    for d in ((0.2, 3.6), (3.4, 0.2)):
        W.box((-3.6, -12.7, 9.6), (d[0], 0.2, d[1]), dk)
    W.build()
    for sx in (-1, 1):
        S = Batch("ba_side%d" % sx)
        S.box((sx * 8.5, 0, H / 2), (1.0, 28, H), b1)
        _bricks(S, b2, "y", sx * 8.0, -13, 13, H, -sx)
        for y in (-9.0, 2.0):
            S.box((sx * 7.8, y, H / 2), (0.35, 0.35, H), dk)
        cutaway(S.build(), (sx * 8.0, 0, 0), (-sx, 0, 0))
    P = Batch("ba_props")
    P.box((-5.4, -10.4, 1.7), (4.6, 2.8, 3.4), mat("ba_bin", "#2f6b52", 0.6))
    P.box((-5.4, -10.3, 3.55), (4.9, 3.1, 0.35), dk)
    wood = mat("ba_crate", "#a8743f", 0.85)
    for (x, y, z, s) in ((6.0, -9.6, 1.1, 2.2), (6.3, -9.8, 3.1, 1.8), (-6.4, -5.6, 0.9, 1.8)):
        P.box((x, y, z), (s, s, s), wood)
        P.box((x, y + s / 2, z), (s * 0.8, 0.12, 0.25), mat("ba_crate2", "#8a5a34", 0.85))
    dirt = mat("ba_dirt", "#5b4632", 1.0)
    for (x, y, sx, sy) in ((0, -0.5, 9, 5), (-2.5, -4, 6, 3.5), (3, 2.5, 5, 3)):
        P.box((x, y, 0.02), (sx, sy, 0.04), dirt)
    P.build()
    for (x, y, s) in ((-3.0, -9.6, 1.1), (6.2, -6.4, 1.0), (-6.6, -7.6, 0.9)):
        r = proplib.build("trash_bag")
        r.location, r.scale = (x, y, 0), (s, s, s)
    r = proplib.build("puddle")
    r.location = (4.0, -4.6, 0.03)
    k = proplib.Kit("ba_lights")
    proplib._light(k, (3.4, -9.5, 7.0), "#ffc27a", 700.0, 0.8)
    proplib._light(k, (0, 9.0, 9.0), "#a9bdff", 900.0, 3.0)
