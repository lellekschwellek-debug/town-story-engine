"""snow_house: the FRONT of a small house in the snow, seen from the garden (saved set; metadata in snow_house.json).

House wall at y -6 with a big window hole (x -0.7..5.7, z 2.4..8.4) and a door hole (x -7.9..-4.1, z 0..6.4). Behind them a dark
shallow room: hang "curtain" props at y -7.6 (closed x 0.45 and 4.55), stand people inside at y -9. Close the door with a
"door_leaf" at [-7.85, -6.0, 0] (scale 1.06; open = yaw -100 into the garden). Looks "snow_night", "snow_day" and "house_night" (no snow); "snowfall" prop for the storm.
Built for "Never OPEN the Curtains".
"""
import maze_kit as M
import proplib
import sets_school as K
from sets import Batch, grass_mat, mat, emit_mat, plane, cutaway, _noise_mat

def build(rng, lk):
    m = M.materials(lk)
    night = lk.get("night")
    snow = _noise_mat("sh_snow", "#eef4ff", "#ffffff", scale=10.0, rough=0.55, bump=0.25, detail=5)
    green = lk.get("green")                                            # look "house_night": the same house without snow
    plane("sh_ground", -700, -700, 700, 700, 0.0, grass_mat("sh_lawn") if green else snow)
    wall, board = mat("sh_wall", "#b5685a", 0.85), mat("sh_board", "#a15a4d", 0.85)
    trim, cap, roof = mat("sh_trim", "#fff7e8", 0.6), mat("sh_cap", "#5b617a" if green else "#f7fbff", 0.5), mat("sh_roof", "#4a4f63", 0.8)
    B = Batch("sh_house")
    for (a, b, c, d) in ((-12, -7.9, 0, 11), (-7.9, -4.1, 6.4, 11), (-4.1, -0.7, 0, 11), (-0.7, 5.7, 0, 2.4), (-0.7, 5.7, 8.4, 11), (5.7, 12, 0, 11)):
        B.box(((a + b) / 2, -6.25, (c + d) / 2), (b - a, 0.5, d - c), wall)
        z = c + 0.9
        while z < d - 0.2:
            B.box(((a + b) / 2, -5.98, z), (b - a, 0.08, 0.1), board)
            z += 1.0
    for x in (-0.85, 5.85):
        B.box((x, -5.95, 5.4), (0.45, 0.7, 6.8), trim)
    for z in (2.2, 8.6):
        B.box((2.5, -5.8 if z < 5 else -5.95, z), (7.4, 1.2 if z < 5 else 0.7, 0.4), trim)
    B.box((2.5, -5.7, 2.5), (7.2, 0.9, 0.22), cap)
    for x in (0.9, 4.1):
        B.box((x, -6.2, 5.4), (0.14, 0.2, 6.0), trim)
    for x in (-8.05, -3.95):
        B.box((x, -5.95, 3.3), (0.4, 0.7, 6.6), trim)
    B.box((-6.0, -5.95, 6.6), (4.5, 0.7, 0.4), trim)
    B.box((-6.0, -4.6, 0.12), (5.0, 2.8, 0.24), mat("sh_step", "#9aa3b2", 0.8))
    B.box((0, -5.6, 11.3), (27, 3.4, 0.6), roof)
    B.box((0, -5.5, 11.8), (27, 3.6, 0.6), cap)
    for k in range(4):
        B.box((0, -8.4 - k * 2.2, 12.2 + k * 1.3), (26 - k * 1.5, 4.4, 1.6), cap)
    for i in range(0 if green else 14):                                                # icicles
        B.box((-11 + i * 1.7, -4.1, 10.7 - 0.2 * (i * 5 % 3)), (0.16, 0.16, 0.8 + 0.4 * (i * 5 % 3)), mat("sh_ice", "#cfe8ff", 0.2))
    dark = mat("sh_in", "#2a2f4a" if night else "#3b3a4e", 1.0)
    B.box((0, -14.0, 5.5), (24, 0.3, 11), dark)                        # the room inside
    for x in (-12, 12):
        B.box((x, -10.0, 5.5), (0.3, 8, 11), dark)
    B.box((0, -10.0, 0.05), (24, 8, 0.1), mat("sh_infl", "#4a3426", 0.9))
    B.box((0, -10.0, 10.9), (24, 8, 0.2), dark)
    B.box((-1.8, -13.6, 2.0), (5.0, 0.8, 4.0), mat("sh_shelf", "#4d3322", 0.8))
    for sx in (-1, 1):                                                 # garden fence
        for i in range(12):
            B.box((sx * (13.5 + i * 1.3), -4.6, 1.1), (0.7, 0.2, 2.2), trim)
        B.box((sx * 20.6, -4.6, 1.3), (15, 0.16, 0.3), trim)
        B.box((sx * 20.6, -4.6, 2.3), (15.6, 0.5, 0.25), cap)
    M.houses(B, m, rng, [(-34, -20, 0, 1.3), (34, -22, 0, 1.4), (-62, -34, 0, 1.4), (62, -30, 0, 1.4)], night)
    trunk, leaf = mat("sh_trunk", "#5e4028", 0.8), mat("sh_leaf", "#2c5a48", 0.85)
    for (x, y, s) in ((-19, -14, 1.3), (19, -13, 1.5), (-47, -22, 1.7), (48, -20, 1.6), (-26, -30, 1.8), (25, -32, 1.7), (0, -40, 2)):
        B.box((x, y, 1.4 * s), (0.9 * s, 0.9 * s, 2.8 * s), trunk)
        for i, (w, z) in enumerate(((6.0, 3.4), (4.6, 5.6), (3.2, 7.6), (1.8, 9.4))):
            B.box((x, y, z * s), (w * s, w * s, 1.6 * s), leaf)
            if not green:
                B.box((x, y, (z + 0.95) * s), (w * s * 0.86, w * s * 0.86, 0.35 * s), cap)
    B.build()
    k = proplib.Kit("sh_lights")
    proplib._light(k, (0, 7.0, 7.5), "#c9d8ff", 700.0 if night else 500.0, 2.0)
    proplib._light(k, (2.5, -9.4, 9.6), "#ffcf8a", 320.0 if night else 120.0, 1.0)
