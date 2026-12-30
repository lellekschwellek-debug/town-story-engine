"""pet_plaza: the town square where pets are adopted, traded and shown (built for "Potato", 2026-12-28).

Actors on a pale plaza around the origin. Behind them (-y): the PET NURSERY (pastel, giant spotted egg on the roof),
two striped trading stalls at x -21 / 21, flower beds, round trees and houses; more houses behind the camera."""
import math

import maze_kit as M
import sets_school as K
from sets import Batch, concrete_mat, grass_mat, mat, emit_mat, plane


def _stall(B, x, y, c):
    wood, white = mat("pp_wood", "#c68b59", 0.8), mat("pp_white", "#ffffff", 0.7)
    B.box((x, y, 1.5), (7.0, 2.6, 3.0), wood)
    B.box((x, y, 3.1), (7.6, 3.2, 0.3), white)
    for sx in (-1, 1):
        B.box((x + sx * 3.4, y, 3.8), (0.35, 0.35, 7.6), white)
    for i in range(8):
        B.box((x - 3.85 + i * 1.1, y + 0.5, 7.5), (1.1, 4.4, 0.35), c if i % 2 else white)
        B.box((x - 3.85 + i * 1.1, y + 2.75, 7.0), (1.1, 0.2, 1.1), c if i % 2 else white)


def build(rng, lk):
    m = M.materials(lk)
    plane("pp_grass", -700, -700, 700, 700, 0.0, grass_mat("pp_lawn"))
    G = Batch("pp_ground")
    G.box((0, 0.0, 0.04), (58, 40, 0.08), concrete_mat("pp_plaza", "#f0dfc8"))
    ring = mat("pp_ring", "#ffc9de", 0.8)
    for a in range(48):                                                     # pink ring in the paving
        t = 2 * math.pi * a / 48
        G.box((math.cos(t) * 13, math.sin(t) * 13 - 1, 0.09), (1.72, 0.9, 0.03), ring, yaw=math.degrees(t) + 90)
    G.box((0, 60, 0.035), (12, 82, 0.07), concrete_mat("pp_road", "#d9cdbd"))
    G.build(shadows=False)

    B = Batch("pp_nursery")                                                 # the nursery
    wall, trim, roof = mat("pp_wall", "#bfe6ff", 0.8), mat("pp_trim", "#ffffff", 0.7), mat("pp_roof", "#ff8fb8", 0.7)
    B.box((0, -34, 6.0), (34, 14, 12), wall)
    B.box((0, -34, 12.4), (36, 16, 0.9), trim)
    B.box((0, -34, 13.4), (30, 12, 1.4), roof)
    B.box((0, -26.8, 3.4), (6.4, 0.5, 6.8), trim)
    for sx in (-1, 1):
        B.box((sx * 1.4, -26.5, 3.1), (2.5, 0.3, 6.0), mat("pp_door", "#6cc4f5", 0.4))
        B.box((sx * 10.5, -26.85, 5.2), (7.0, 0.4, 5.0), trim)
        B.box((sx * 10.5, -26.65, 5.2), (6.0, 0.3, 4.0), emit_mat("pp_window", "#fff1b8", 0.8))
    B.box((0, -26.6, 9.4), (18.0, 0.5, 2.6), roof)
    B.build()
    K.text("PET NURSERY", (0, -26.25, 8.8), 1.9, "#ffffff", emit=0.5)
    import proplib
    k = proplib.Kit("pp_giant_egg")
    k.sphere(5.0, (0, 0, 5.0), "#fff4e0", scale=(0.86, 0.86, 1.15), rough=0.4)
    for (x, z, r, c) in ((-1.8, 6.5, 1.1, "#60a5fa"), (1.6, 7.6, 0.9, "#f472b6"), (1.9, 4.2, 1.2, "#facc15"), (-0.9, 3.4, 0.9, "#4ade80"),
                         (-0.2, 9.0, 0.8, "#facc15"), (-2.9, 4.3, 0.8, "#f472b6")):
        R = 4.2 * math.sqrt(max(0.05, 1 - ((z - 5) / 5.75) ** 2 - (x / 4.4) ** 2))
        k.sphere(r, (x, R, z), c, scale=(1, 0.35, 1), rough=0.4)
    k.root.location = (0, -32, 13.6)

    S = Batch("pp_stalls")
    _stall(S, -21, -15, mat("pp_blue", "#3b9bf0", 0.7))
    _stall(S, 21, -15, mat("pp_green", "#34c77b", 0.7))
    S.build()
    K.text("TRADE", (-21, -13.55, 1.1), 1.4, "#ffffff", emit=0.3)
    K.text("TRADE", (21, -13.55, 1.1), 1.4, "#ffffff", emit=0.3)
    F = Batch("pp_flowers")
    leaf, trunk = mat("pp_leaf", "#4fb548", 0.85), mat("pp_trunk", "#7a4f2c", 0.8)
    for sx in (-1, 1):
        F.box((sx * 10.5, -22.5, 0.5), (11, 2.6, 1.0), mat("pp_bed", "#e9d2b4", 0.8))
        for i in range(12):
            c = ("#ff6b9a", "#ffd23f", "#ffffff", "#a78bfa")[i % 4]
            F.box((sx * 10.5 - 5 + i * 0.9, -22.3 + 0.5 * (i % 2), 1.35), (0.55, 0.55, 0.7), mat("pp_fl" + c[1:], c, 0.7))
    for (x, y, s) in ((-31, -20, 1.2), (32, -21, 1.3), (-38, -2, 1.1), (38, 0, 1.1), (-24, -40, 1.4), (25, -42, 1.4), (-34, 24, 1.2), (34, 26, 1.2)):
        K._round_tree(F, x, y, s, leaf, trunk, rng)
    M.houses(F, m, rng, [(-52, -14, 270, 1.2), (52, -14, 90, 1.2), (-44, -52, 180, 1.2), (46, -54, 180, 1.2), (-54, 18, 270, 1.1), (54, 20, 90, 1.1),
                         (-22, 52, 180, 1.1), (22, 52, 180, 1.1), (-48, 50, 180, 1.0), (48, 50, 180, 1.0), (0, -72, 180, 1.4)], False)
    F.build()
