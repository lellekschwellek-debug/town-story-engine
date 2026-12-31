"""town_street: the good-looking town street (saved set; metadata in town_street.json).

Same layout as night_street (road along y, x -7..7, pavements at x +-9.5, houses both sides), but with textured brick, wood
and plaster houses, shops with awnings, round trees, lamps, flower beds and real shadows. Looks: "town_day" (warm afternoon),
"town_night" (lit windows and lamps), "town_red" (blood sky). Built for "The Secret LEVEL", part 2.
"""
import random

import proplib
import town_kit as K
from sets import Batch, asphalt_mat, concrete_mat, grass_mat, mat, plane


def build(rng, lk):
    r = random.Random(11)
    night, red = bool(lk.get("night")), "red" in lk.get("name", "")
    M = K.mats(night or red, red)
    plane("ts_grass", -700, -700, 700, 700, 0.0, grass_mat("ts_lawn"))
    G = Batch("ts_road")
    G.box((0, 0, 0.03), (14, 260, 0.06), asphalt_mat("ts_road"))
    for sx in (-1, 1):
        G.box((sx * 9.9, 0, 0.09), (4.4, 260, 0.18), concrete_mat("ts_walk"))
    G.build(shadows=False)
    L = Batch("ts_lines")
    white, curb = mat("ts_white", "#e6e4dc", 0.8), mat("ts_curb", "#b4b1ad", 0.9)
    for y in range(-120, 60, 8):
        L.box((0, y, 0.065), (0.35, 3.6, 0.02), white)
    for sx in (-1, 1):
        for y in range(-120, 50, 3):
            L.box((sx * 7.45, y, 0.13), (0.55, 2.9, 0.26), curb)
        for i in range(5):                                   # crosswalk further down the road
            L.box((sx * (1.3 + i * 1.25), -19, 0.067), (0.7, 3.4, 0.02), white)
    for (x, y) in ((3.4, -9.5), (-3.2, -29)):
        L.cone((x, y, 0.062), 0.95, 0.95, 0.02, M["metal"], sides=18)
    L.build(shadows=False)
    F = Batch("ts_houses")
    left = [(-8, "shop", 1, "BAKERY"), (-24, "siding", 0, None), (-40, "brick", 0, None), (-56, "plaster", 2, None), (10, "brick", 1, None), (27, "siding", 2, None)]
    right = [(-8, "brick", 2, None), (-24, "plaster", 0, None), (-40, "shop", 2, "TOYS"), (-56, "siding", 1, None), (10, "siding", 4, None), (27, "plaster", 1, None)]
    for sx, row in ((1, left), (-1, right)):
        for (y, st, seed, sign) in row:
            K.house(F, M, st, sx * 20.5, y, 90 if sx > 0 else 270, w=13.4, d=11, seed=seed, sign=sign)
    for (x, st, seed) in ((0, "brick", 3), (-16, "plaster", 4), (16, "siding", 6), (-32, "brick", 4), (32, "brick", 5)):
        K.house(F, M, st, x, -82, 0, w=14, d=12, seed=seed)
    for sx in (-1, 1):                                       # picket fences between the houses
        for y0 in (-16, -32, -48, 1, 18):
            for i in range(6):
                F.box((sx * 14.0, y0 - 1.25 + i * 0.5, 0.95), (0.16, 0.36, 1.9), M["fence"])
            for z in (0.6, 1.45):
                F.box((sx * 14.05, y0, z), (0.12, 3.2, 0.2), M["fence"])
    K.uv_box(F.build())
    for sx in (-1, 1):
        for y in (-16, -32, -49, 18):
            K.tree(M, r, sx * 16.2, y, r.uniform(0.95, 1.2))
    for x in (-24, -8, 8, 24):
        K.tree(M, r, x, -72, 1.25)
    k = proplib.Kit("ts_small")
    for sx in (-1, 1):
        for y in (-20.5, -27.5, -51.5, 6, 14):
            K.bush(k, r, sx * 13.6, y, 1.0)
        for y in (-3, -17, -33, -49, 13):
            K.lamp(k, sx * 8.3, y, sx, night or red)
            if (night or red) and y in (-3, -17):
                proplib._light(k, (sx * 7.0, y, 7.2), "#ffb866", 420.0 if night else 200.0, 0.5)
    for (x, y) in ((11.4, -14.6), (-11.4, -3.2)):            # benches
        k.box((0.9, 3.4, 0.2), (x, y, 1.2), "#a86a3a", rough=0.8)
        k.box((0.2, 3.4, 1.0), (x + (0.45 if x > 0 else -0.45), y, 1.9), "#a86a3a", rough=0.8)
        for d in (-1.4, 1.4):
            k.box((0.8, 0.2, 1.1), (x, y + d, 0.6), "#2b303c", rough=0.4)
    for (x, y) in ((11.6, -10.6), (-11.6, -13.6)):           # post box, hydrant
        k.box((1.1, 1.1, 2.2), (x, y, 1.7), "#c8202c" if x > 0 else "#2f6fc0", rough=0.35, bevel=0.12)
        k.box((0.3, 0.3, 0.8), (x, y, 0.4), "#2b303c")
