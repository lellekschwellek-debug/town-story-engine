"""grandma_room: Grandma's small old living room with one front door (saved set; metadata in grandma_room.json).

The front door is a real hole in the back wall: x -2..2, y -9, 6.2 high, black night behind it. Hang a "door_leaf" prop
in it at pos [-1.8, -8.8, 0], scale 1.05 (yaw 0 = closed, swing it open with a path to yaw 100). Fireplace on
screen-left (+x), armchair and window on screen-right (-x). Indoor: walls are cutaways. Built for "One Too MANY".
"""
import proplib
import sets as S
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -13.0, 13.0, -9.0, 11.0, 10.5


def build(rng, lk):
    plane("gr_floor", X0 - 30, Y0, X1 + 30, Y1 + 30, 0.0, _noise_mat("gr_floor", "#7d5130", "#6b4426", scale=6.0, rough=0.6, bump=0.1))
    plane("gr_out", -40, Y0 - 40, 40, Y0, -0.02, mat("gr_out", "#0b1220", 1.0))
    wall, stripe, low, trim = mat("gr_wall", "#7d9a80", 0.85), mat("gr_stripe", "#6d8a71", 0.85), mat("gr_low", "#5a3820", 0.7), mat("gr_trim", "#e8dcc3", 0.6)
    night = emit_mat("gr_night", "#22356e" if lk.get("night") else "#bfe3ff", 0.6 if lk.get("night") else 1.4)

    def seg(B, x0, x1, z0, z1, m, y=Y0 - 0.25, d=0.5):
        B.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, d, z1 - z0), m)

    B = Batch("gr_back")
    for a, b in ((X0, -2.0), (2.0, X1)):
        seg(B, a, b, 0, 3, low)
        seg(B, a, b, 3, H, wall)
    seg(B, -2.0, 2.0, 6.2, H, wall)
    for i in range(13):
        x = X0 + 1 + i * 2
        if abs(x) > 2.4:
            B.box((x, Y0 + 0.02, (3 + H) / 2), (0.7, 0.06, H - 3), stripe)
    for x in (-2.2, 2.2):
        B.box((x, Y0 + 0.1, 3.2), (0.4, 0.3, 6.4), trim)
    B.box((0, Y0 + 0.1, 6.45), (4.8, 0.3, 0.5), trim)
    B.box((-7.6, Y0 + 0.1, 6.2), (4.2, 0.2, 4.0), trim)                          # window
    B.box((-7.6, Y0 + 0.2, 6.2), (3.7, 0.1, 3.5), night)
    B.box((-7.6, Y0 + 0.28, 6.2), (0.18, 0.1, 3.5), trim)
    B.box((-7.6, Y0 + 0.28, 6.2), (3.7, 0.1, 0.18), trim)
    for x in (-10.0, -5.2):
        B.box((x, Y0 + 0.4, 6.0), (0.9, 0.4, 5.4), mat("gr_curtain", "#8e2f3f", 0.9))
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for nm, x, n in (("gr_left", X0 - 0.25, (1, 0, 0)), ("gr_right", X1 + 0.25, (-1, 0, 0))):
        B = Batch(nm)
        B.box((x, 1.0, 1.5), (0.5, Y1 - Y0, 3.0), low)
        B.box((x, 1.0, (3 + H) / 2), (0.5, Y1 - Y0, H - 3), wall)
        cutaway(B.build(), (X0 if n[0] > 0 else X1, 0, 0), n)
    F = Batch("gr_fire")                                                         # fireplace on the back wall
    brick, dark = mat("gr_brick", "#8c4a3a", 0.9), mat("gr_dark", "#1c1412", 0.9)
    F.box((7.8, Y0 + 0.9, 2.4), (5.4, 1.8, 4.8), brick)
    F.box((7.8, Y0 + 1.82, 1.6), (3.2, 0.1, 2.6), dark)
    F.box((7.8, Y0 + 1.1, 4.95), (6.2, 2.4, 0.4), low)
    F.box((7.8, Y0 + 0.6, 7.6), (4.0, 1.2, 5.2), brick)
    for x, h, c in ((7.0, 1.0, "#ff7a1a"), (7.8, 1.5, "#ffb52e"), (8.6, 0.9, "#ff7a1a")):
        F.cone((x, Y0 + 2.05, 0.35), 0.42, 0.02, h, emit_mat("gr_fl" + str(h), c, 3.0), sides=7)
    F.build()
    A = Batch("gr_chair")                                                        # armchair + rug
    arm = mat("gr_arm", "#7a3b52", 0.9)
    A.box((-8.6, -5.6, 1.0), (3.2, 3.0, 1.4), arm)
    A.box((-8.6, -6.9, 2.6), (3.2, 0.8, 3.2), arm)
    for x in (-10.2, -7.0):
        A.box((x, -5.6, 1.5), (0.7, 3.0, 2.2), arm)
    A.box((0, 0.0, 0.03), (13.0, 9.0, 0.06), mat("gr_rug", "#7c2d3a", 0.95))
    A.box((0, 0.0, 0.05), (11.6, 7.6, 0.06), mat("gr_rug2", "#b88a4a", 0.95))
    A.box((0, 0.0, 0.07), (10.8, 6.8, 0.06), mat("gr_rug3", "#7c2d3a", 0.95))
    A.build()
    C = Batch("gr_ceiling")
    C.box((0, 0, H + 0.2), (90, 80, 0.4), mat("gr_ceil", "#5b5148", 0.95))
    for x in (-9, -3, 3, 9):
        C.box((x, 1.0, H - 0.2), (0.7, 20.0, 0.5), low)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    k = proplib.Kit("gr_lights")
    proplib._light(k, (7.8, Y0 + 4.0, 2.4), "#ff9a45", 700.0, 1.0)
    proplib._light(k, (0, 5.0, 8.5), "#ffd9a8", 900.0 if lk.get("night") else 1800.0, 2.0)
