"""mirror_hall: the upstairs hallway of a family house (saved set; metadata in mirror_hall.json).

Purple wallpaper, two closed doors in the back wall (x -8 and 8), family pictures, a long red runner, a small table with a
vase. The middle of the back wall is free: stand a "mirror_big" prop there or anywhere on the floor (the person inside it is a
real character 0.5 to 3 studs behind the frame). Indoor: walls are cutaways. Built for "Never BLINK First".
"""
import proplib
from sets import Batch, mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -14.0, 14.0, -11.0, 12.0, 11.0


def build(rng, lk):
    night = lk.get("night")
    plane("mh_floor", X0 - 30, Y0, X1 + 30, Y1 + 30, 0.0, _noise_mat("mh_floor", "#8a5a36", "#744829", scale=6.0, rough=0.6, bump=0.1))
    plane("mh_out", -40, Y0 - 40, 40, Y0, -0.02, mat("mh_out", "#0b1220", 1.0))
    wall, stripe = mat("mh_wall", "#8f7fb0", 0.85), mat("mh_stripe", "#8273a4", 0.85)
    low, trim, wood = mat("mh_low", "#efe6d6", 0.7), mat("mh_trim", "#fff7e8", 0.6), mat("mh_door", "#7a4a2a", 0.6)
    B = Batch("mh_back")
    B.box((0, Y0 - 0.25, H / 2), (X1 - X0, 0.5, H), wall)
    for i in range(14):
        B.box((X0 + 1 + i * 2, Y0 + 0.02, H / 2), (0.7, 0.06, H), stripe)
    B.box((0, Y0 + 0.05, 1.3), (X1 - X0, 0.14, 2.6), low)
    B.box((0, Y0 + 0.1, 2.65), (X1 - X0, 0.24, 0.2), trim)
    for x in (-9.0, 9.0):
        B.box((x, Y0 + 0.12, 3.4), (5.0, 0.3, 6.8), trim)
        B.box((x, Y0 + 0.24, 3.2), (4.2, 0.2, 6.4), wood)
        for z in (1.8, 4.6):
            B.box((x, Y0 + 0.36, z), (3.0, 0.08, 2.2), mat("mh_door2", "#8c5733", 0.6))
        B.box((x - 1.6, Y0 + 0.45, 3.2), (0.3, 0.25, 0.3), mat("mh_knob", "#e0b04a", 0.3))
    for (x, z, w, h, c) in ((-4.9, 6.6, 1.7, 2.1, "#f59e0b"), (4.9, 6.6, 1.7, 2.1, "#38bdf8"), (4.8, 4.2, 1.4, 1.4, "#4ade80")):
        B.box((x, Y0 + 0.12, z), (w + 0.3, 0.16, h + 0.3), wood)
        B.box((x, Y0 + 0.22, z), (w, 0.06, h), mat("mh_pic" + c, c, 0.6))
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for nm, x, n in (("mh_left", X0 - 0.25, (1, 0, 0)), ("mh_right", X1 + 0.25, (-1, 0, 0))):
        B = Batch(nm)
        B.box((x, 1.0, 1.3), (0.6, Y1 - Y0, 2.6), low)
        B.box((x, 1.0, (2.6 + H) / 2), (0.5, Y1 - Y0, H - 2.6), wall)
        cutaway(B.build(), (X0 if n[0] > 0 else X1, 0, 0), n)
    A = Batch("mh_rug")
    A.box((0, 0.5, 0.03), (22.0, 8.0, 0.06), mat("mh_rug", "#a8324a", 0.95))
    A.box((0, 0.5, 0.05), (21.0, 7.0, 0.06), mat("mh_rug2", "#e0a84a", 0.95))
    A.box((0, 0.5, 0.07), (20.4, 6.4, 0.06), mat("mh_rug3", "#a8324a", 0.95))
    A.build()
    C = Batch("mh_ceiling")
    C.box((0, 0, H + 0.2), (90, 80, 0.4), mat("mh_ceil", "#d9d2e4", 0.95))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    k = proplib.Kit("mh_lights")
    proplib._light(k, (0, 8.0, 6.4), "#ffd9a8", 520.0 if night else 1700.0, 2.0)
