"""small_bathroom: a small bathroom with one small window (saved set; metadata in small_bathroom.json).

The window is a real hole (x -2..2, z 3.4..7.4) in the back wall at y -7: someone outside at y -8.6 shows head and chest.
Sink and mirror on screen-left (+x), bathtub on screen-right. Look "room" by day, "horror_room" at night.
Built for "Never OPEN the Curtains".
"""
import proplib
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X, Y0, Y1, H = 10.0, -7.0, 11.0, 11.0


def build(rng, lk):
    night = lk.get("night")
    plane("br_floor", -X - 20, Y0, X + 20, Y1 + 20, 0.0, K.checker_mat("br_floor", "#dfe7ee", "#8fb3c4", 1.6))
    plane("br_out", -60, Y0 - 60, 60, Y0, -0.02, mat("br_out", "#26345c", 1.0))
    tile, line = mat("br_tile", "#a9cfd6", 0.4), mat("br_line", "#86b3bc", 0.5)
    trim, white = mat("br_trim", "#fff7e8", 0.6), mat("br_white", "#f7fafc", 0.25)
    steel = mat("br_steel", "#b8c1cc", 0.3)
    sky = Batch("br_sky")
    sky.box((0, -34, 14), (110, 0.3, 40), emit_mat("br_sky", "#34488c" if night else "#a9d8ff", 0.9 if night else 1.5))
    for i in range(11):
        sky.box((-28 + i * 6, -30 + (i % 2), 2 + (i * 5 % 4) / 2), (4.0, 1, 4 + (i * 5 % 4)), mat("br_far", "#2b3d72", 1.0))
    sky.build(shadows=False)
    B = Batch("br_back")
    for (a, b, c, d) in ((-X, -2, 0, H), (2, X, 0, H), (-2, 2, 0, 3.4), (-2, 2, 7.4, H)):
        B.box(((a + b) / 2, Y0 - 0.25, (c + d) / 2), (b - a, 0.5, d - c), tile)
        for z in range(1, 11):
            if c <= z <= d:
                B.box(((a + b) / 2, Y0 + 0.01, z), (b - a, 0.04, 0.06), line)
    for x in (-2.1, 2.1):
        B.box((x, Y0, 5.4), (0.35, 0.8, 4.6), trim)
    for z in (3.25, 7.55):
        B.box((0, Y0 + 0.1, z), (4.6, 1.0, 0.35), trim)
    B.box((0, Y0 - 0.2, 6.7), (4.0, 0.2, 0.14), trim)
    B.box((5.6, Y0 + 0.15, 6.4), (3.0, 0.2, 3.4), steel)               # mirror cabinet over the sink
    B.box((5.6, Y0 + 0.27, 6.4), (2.6, 0.06, 3.0), mat("br_mirror", "#cfe4f2", 0.15))
    B.box((5.6, Y0 + 1.1, 3.1), (3.4, 2.2, 0.6), white)
    B.box((5.6, Y0 + 0.9, 1.4), (1.0, 1.0, 2.8), white)
    B.box((5.6, Y0 + 0.5, 3.8), (0.25, 0.8, 0.5), steel)
    B.box((-6.2, Y0 + 1.9, 1.3), (6.6, 3.4, 2.6), white)               # bathtub
    B.box((-6.2, Y0 + 1.9, 2.62), (5.8, 2.6, 0.06), mat("br_tub", "#cfdbe4", 0.3))
    B.box((-6.2, Y0 + 0.4, 5.6), (0.2, 0.3, 6.0), steel)
    B.box((-6.2, Y0 + 0.9, 8.6), (0.9, 0.9, 0.25), steel)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for nm, x, n in (("br_left", -X - 0.25, 1), ("br_right", X + 0.25, -1)):
        S = Batch(nm)
        S.box((x, 2.0, H / 2), (0.5, Y1 - Y0, H), tile)
        cutaway(S.build(), (-X if n > 0 else X, 0, 0), (n, 0, 0))
    R = Batch("br_mat")
    R.box((0.5, -2.2, 0.06), (6.0, 3.4, 0.12), mat("br_mat", "#e0686f", 0.95))
    R.build()
    C = Batch("br_ceiling")
    C.box((0, 0, H + 0.2), (90, 14.4, 0.4), mat("br_ceil", "#8b98a8", 0.95))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    k = proplib.Kit("br_lights")
    proplib._light(k, (0, 7.0, 6.6), "#dfeaff", 320.0 if night else 1500.0, 2.0)
    proplib._light(k, (0.5, -4.4, 8.6), "#9db8ff", 60.0, 1.5)
    proplib._light(k, (1.0, -12.0, 8.5), "#b9ccff", 700.0, 1.5)
