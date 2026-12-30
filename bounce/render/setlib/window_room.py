"""window_room: a bedroom with a REAL big window in the back wall (saved set; metadata in window_room.json).

The window is an open hole (x -1.7..4.7, z 2.2..8.6) in the wall at y -9: people can stand outside at y -10.5 and be seen from
the shoulders up. Hang two "curtain" props at y -7.6: closed x -0.55 and 3.55, open x -3.3 and 6.3 (slide them with a path);
someone fits between curtain and glass at y -8.5. Bed on screen-right (seat "bed"), door on screen-left (x 10; look "horror_door"
leaves it open for a "door_leaf" at [8.15, -8.75, 0]). Built for "Never OPEN the Curtains".
"""
import proplib
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X, Y0, Y1, H = 13.0, -9.0, 11.0, 11.0


def build(rng, lk):
    night = lk.get("night")
    plane("wr_floor", -X - 20, Y0, X + 20, Y1 + 20, 0.0, _noise_mat("wr_floor", "#8a5a36", "#744829", scale=6.0, rough=0.6, bump=0.1))
    plane("wr_out", -60, Y0 - 60, 60, Y0, -0.02, mat("wr_out", "#26345c" if night else "#7fae6b", 1.0))
    wall, low = mat("wr_wall", "#6f86a8", 0.85), mat("wr_low", "#e9e2d2", 0.7)
    trim, wood = mat("wr_trim", "#fff7e8", 0.6), mat("wr_wood", "#7a4a2a", 0.6)
    sky = Batch("wr_sky")                                              # the night outside: sky, moon, far trees and houses
    sky.box((0, -44, 14), (120, 0.3, 40), emit_mat("wr_sky", "#34488c" if night else "#a9d8ff", 0.9 if night else 1.5))
    dark = mat("wr_far", "#141d42" if night else "#5a8f5a", 1.0)
    for i in range(13):
        sky.box((-36 + i * 6 + (i % 3), -38 + (i % 2), 1.5 + (i * 7 % 4) / 2), (4.6, 1, 3 + (i * 7 % 4)), dark)
    sky.build(shadows=False)
    B = Batch("wr_back")
    top, bot = 8.6, 2.2
    door = lk.get("open_door")
    parts = [(-X, -1.7, 0, H), (-1.7, 4.7, 0, bot), (-1.7, 4.7, top, H), (4.7, 8.1, 0, H), (8.1, 11.9, 6.4, H), (11.9, X, 0, H)]
    for (a, b, c, d) in parts:
        B.box(((a + b) / 2, Y0 - 0.25, (c + d) / 2), (b - a, 0.5, d - c), wall)
        if c == 0:
            B.box(((a + b) / 2, Y0 + 0.05, 0.5), (b - a, 0.14, 1.0), low)
    for x in (-1.85, 4.85):
        B.box((x, Y0, (top + bot) / 2), (0.4, 0.8, top - bot + 0.8), trim)
    for z in (bot - 0.15, top + 0.15):
        B.box((1.5, Y0 + (0.2 if z < 5 else 0), z), (7.2, 1.2 if z < 5 else 0.8, 0.35), trim)
    for x in (-0.1, 3.1):                                              # window bars (none in front of a face in the middle)
        B.box((x, Y0 - 0.2, 5.4), (0.14, 0.2, 6.4), trim)
    B.box((1.5, Y0 - 0.2, 7.0), (6.4, 0.2, 0.16), trim)
    B.box((1.5, -7.6, 9.45), (14.4, 0.22, 0.22), mat("wr_rod", "#c9962f", 0.35))
    for x in (8.0, 12.0):
        B.box((x, Y0 + 0.12, 3.3), (0.4, 0.5, 6.6), trim)
    B.box((10.0, Y0 + 0.12, 6.6), (4.4, 0.5, 0.4), trim)
    if door:
        B.box((10.0, Y0 - 1.2, 3.2), (6, 0.2, 7), mat("wr_dark", "#080c18", 1.0))
    else:
        B.box((10.0, Y0 - 0.1, 3.2), (3.7, 0.3, 6.4), wood)
        for z in (1.8, 4.6):
            B.box((10.0, Y0 + 0.08, z), (2.7, 0.08, 2.2), mat("wr_wood2", "#8c5733", 0.6))
        B.box((11.4, Y0 + 0.2, 3.2), (0.3, 0.25, 0.3), mat("wr_knob", "#e0b04a", 0.3))
    for (x, z, c) in ((-7.2, 7.4, "#f59e0b"), (-10.2, 6.8, "#4ade80")):
        B.box((x, Y0 + 0.12, z), (2.1, 0.16, 2.6), wood)
        B.box((x, Y0 + 0.22, z), (1.8, 0.06, 2.3), mat("wr_pic" + c, c, 0.6))
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for nm, x, n in (("wr_left", -X - 0.25, 1), ("wr_right", X + 0.25, -1)):
        S = Batch(nm)
        S.box((x, 1.0, H / 2), (0.5, Y1 - Y0, H), wall)
        S.box((x, 1.0, 0.5), (0.7, Y1 - Y0, 1.0), low)
        cutaway(S.build(), (-X if n > 0 else X, 0, 0), (n, 0, 0))
    A = Batch("wr_bed")
    A.box((-8.6, -3.0, 0.9), (6.4, 10.5, 1.8), mat("wr_bed", "#5e3a22", 0.6))
    A.box((-8.6, -3.0, 2.1), (6.0, 10.0, 0.8), mat("wr_matt", "#f4f1ea", 0.7))
    if not lk.get("bare_bed"):
        A.box((-8.6, -1.6, 2.6), (6.2, 7.4, 0.3), mat("wr_blanket", "#3f6fc0", 0.75))
    A.box((-8.6, -7.0, 2.8), (4.0, 1.6, 0.8), mat("wr_pillow", "#fff8e6", 0.8))
    A.box((-8.6, -8.4, 2.6), (6.6, 0.5, 5.2), mat("wr_bed", "#5e3a22", 0.6))
    A.build()
    R = Batch("wr_rug")
    R.box((2.0, -1.0, 0.04), (12.0, 7.6, 0.08), mat("wr_rug", "#5a4a86", 0.95))
    R.box((2.0, -1.0, 0.06), (11.0, 6.6, 0.08), mat("wr_rug2", "#8b78bd", 0.95))
    R.build()
    C = Batch("wr_ceiling")
    C.box((0, 0, H + 0.2), (90, 18.4, 0.4), mat("wr_ceil", "#7b83a3", 0.95))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    k = proplib.Kit("wr_lights")
    proplib._light(k, (0, 7.0, 5.4), "#ffd9a8", 420.0 if night else 1700.0, 2.0)
    proplib._light(k, (1.5, -16.0, 9.0), "#9db8ff", 700.0 if night else 1500.0, 1.5)      # moonlight on whoever stands outside
