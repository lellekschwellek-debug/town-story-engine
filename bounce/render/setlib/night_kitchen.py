"""night_kitchen: a small dark family kitchen (saved set; metadata in night_kitchen.json).

Kitchen table (y -4, "on": "kitchen_table") with one chair behind it (seat "chair"). The back wall is bare between x -7 and 7:
room for a big "wall_shadow" prop at [x, -11.7, z]. Fridge and window on screen-left (+x), stove and shelves on screen-right.
Indoor: walls and ceiling are cutaways. Built for "Own Shadow"."""
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -14.0, 14.0, -12.0, 11.0, 11.0


def build(rng, lk):
    plane("nk_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, K.checker_mat("nk_floor", "#8d98a8", "#5b6677", 2.0))
    wall, trim = mat("nk_wall", "#9fb3a8", 0.9), mat("nk_trim", "#d8d3c4", 0.6)
    B = Batch("nk_back")
    B.box((0, Y0 - 0.25, H / 2), (X1 - X0, 0.5, H), wall)
    B.box((0, Y0 + 0.08, 0.35), (X1 - X0, 0.2, 0.7), trim)
    steel, dark, wood = mat("nk_steel", "#b8c1cc", 0.35), mat("nk_dark", "#20262f", 0.5), mat("nk_wood", "#6a4326", 0.6)
    B.box((11.4, Y0 + 1.5, 4.0), (3.8, 3.0, 8.0), steel)                       # fridge
    B.box((11.4, Y0 + 3.05, 5.2), (3.9, 0.08, 0.12), dark)
    B.box((10.0, Y0 + 3.15, 6.3), (0.16, 0.2, 1.6), dark)
    B.box((10.0, Y0 + 3.15, 3.8), (0.16, 0.2, 1.8), dark)
    for i, c in enumerate(("#ef4444", "#facc15", "#60a5fa")):
        B.box((11.0 + i * 0.7, Y0 + 3.08, 6.6 - 0.3 * (i % 2)), (0.35, 0.08, 0.35), mat("nk_mag%d" % i, c, 0.5))
    B.box((-11.0, Y0 + 1.4, 1.7), (6.0, 2.8, 3.4), wood)                       # counter + stove
    B.box((-11.0, Y0 + 1.45, 3.5), (6.2, 3.0, 0.25), trim)
    B.box((-10.2, Y0 + 2.85, 1.8), (2.6, 0.1, 2.2), dark)
    B.box((-11.0, Y0 + 0.9, 8.2), (6.0, 1.8, 2.6), wood)
    for x in (-12.4, -9.6):
        B.box((x, Y0 + 1.85, 8.2), (2.6, 0.12, 2.3), mat("nk_cab", "#7d5231", 0.6))
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for nm, x, n in (("nk_left", X0 - 0.25, (1, 0, 0)), ("nk_right", X1 + 0.25, (-1, 0, 0))):
        W = Batch(nm)
        W.box((x, (Y0 + Y1) / 2, H / 2), (0.5, Y1 - Y0, H), wall)
        s = 1 if n[0] > 0 else -1
        W.box((x + s * 0.3, -3.0, 6.4), (0.1, 4.6, 4.4), trim)
        W.box((x + s * 0.36, -3.0, 6.4), (0.1, 4.0, 3.8), emit_mat("nk_win", "#22356e" if lk.get("night") else "#cfe8ff", 0.6 if lk.get("night") else 1.5))
        cutaway(W.build(), (X0 if s > 0 else X1, 0, 0), n)
    T = Batch("nk_table")
    T.box((0, -4.1, 2.62), (7.0, 3.2, 0.35), wood)
    for x in (-3.1, 3.1):
        for y in (-5.3, -2.9):
            T.box((x, y, 1.25), (0.45, 0.45, 2.5), wood)
    T.box((0, -7.0, 1.4), (1.8, 1.8, 0.3), wood)
    T.box((0, -7.85, 2.8), (1.8, 0.3, 2.8), wood)
    for x in (-0.75, 0.75):
        for y in (-7.7, -6.3):
            T.box((x, y, 0.65), (0.25, 0.25, 1.3), wood)
    T.build()
    C = Batch("nk_ceiling")
    C.box((0, 0, H + 0.2), (90, 80, 0.4), mat("nk_ceil", "#8d8a88", 0.9))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 2.0, H - 0.4), (12.0, 10.0), 900.0, "#cfdcff", shadow=False, square=True)
    S.point((0, 4.0, 8.0), "#a9bfff", 260.0, 2.0)
