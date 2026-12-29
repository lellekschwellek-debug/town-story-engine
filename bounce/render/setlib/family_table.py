"""family_table: a plain family dining room (saved set; metadata in family_table.json).

Long table behind the actors (y -6) with five chairs on the far side (propinfo seats chair1-5, same places as
dining_room), nothing tall on the table, so everybody who sits there is visible. Free wall space at x +-5.5 for a
"family_photo" or "wall_clock" prop (pos [x, -12.6, 5]). Muted colours: cosy with "room", scary with "horror_room" or
"red_room". Indoor: every wall and the ceiling are cutaways. Built for "One Too MANY".
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 11.0, 11.0
    plane("ft_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, _noise_mat("ft_planks", "#6f4a30", "#5e3d27", scale=6.0, rough=0.55, bump=0.1, detail=2))
    wall, wain, trim = mat("ft_wall", "#7f93a6", 0.85), mat("ft_wain", "#46332b", 0.7), mat("ft_trim", "#d9cfbf", 0.6)
    sky = emit_mat("ft_window", "#24386f", 0.5) if lk.get("night") else emit_mat("ft_window", "#cfe8ff", 1.5)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.7), (size[0], size[1], 3.4), wain)
        B.box((cx, cy, 3.4 + (H - 3.4) / 2), (size[0], size[1], H - 3.4), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((0, Y0 + 0.1, 3.45), (X1 - X0, 0.3, 0.3), trim)
        for x in (-11.5, 0.0, 11.5):
            B.box((x, Y0 + 0.2, 6.6), (4.2, 0.2, 4.6), trim)
            B.box((x, Y0 + 0.32, 6.6), (3.7, 0.1, 4.1), sky)
            B.box((x, Y0 + 0.4, 6.6), (0.18, 0.1, 4.1), trim)
            B.box((x, Y0 + 0.4, 6.6), (3.7, 0.1, 0.18), trim)
            for dx in (-2.4, 2.4):
                B.box((x + dx, Y0 + 0.5, 6.4), (0.9, 0.4, 5.6), mat("ft_curtain", "#6d2331", 0.95))

    wall_group("ft_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("ft_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("ft_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall_group("ft_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    T = Batch("table")
    wood = mat("ft_wood", "#4f2f1c", 0.5)
    T.box((0, -6.6, 2.6), (20.0, 3.8, 0.35), wood)
    for x in (-9.3, 9.3):
        for y in (-8.0, -5.2):
            T.box((x, y, 1.2), (0.5, 0.5, 2.4), wood)
    plate = mat("ft_plate", "#d8dbe0", 0.3)
    for x in range(-8, 9, 4):
        T.cone((x, -7.4, 2.78), 0.75, 0.75, 0.06, plate, sides=16)
        T.box((x, -10.0, 1.4), (1.8, 1.8, 0.3), wood)
        T.box((x, -10.85, 2.8), (1.8, 0.3, 2.8), wood)
    for x in (-6.0, 6.0):
        T.box((x, -6.2, 3.0), (0.22, 0.22, 0.5), mat("ft_candle", "#fff3e0", 0.5))
        T.box((x, -6.2, 3.35), (0.14, 0.14, 0.22), emit_mat("ft_flame", "#ffb347", 6.0))
    T.box((0, 1.0, 0.03), (15.0, 8.0, 0.06), mat("ft_rug", "#54303a", 0.95))
    T.box((0, 1.0, 0.05), (14.0, 7.0, 0.06), mat("ft_rug2", "#6b3f49", 0.95))
    T.build()
    S.point((0, -4.0, 7.5), "#ffcf8a", 700.0, 1.0)
    C = Batch("ft_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ft_ceil", "#8d8a88", 0.9))
    C.box((0, -4.0, H - 1.0), (0.1, 0.1, 2.0), mat("ft_cord", "#111111", 0.5))
    C.cone((0, -4.0, H - 2.8), 1.5, 0.5, 0.9, mat("ft_shade", "#8c3b2a", 0.6), sides=16)
    C.box((0, -4.0, H - 2.9), (0.6, 0.6, 0.25), emit_mat("ft_bulb", "#ff3020" if lk.get("name") == "red_room" else "#fff1c1", 7.0))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 1.0, H - 0.4), (12.0, 10.0), 1500.0, "#ffeedd", shadow=not lk.get("night"), square=True)
    K.area_light((0, Y0 + 1.0, 6.0), (30.0, 5.0), 300.0, "#dfe9ff", shadow=False, rot=(math.radians(90), 0, 0))
