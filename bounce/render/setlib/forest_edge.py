"""forest_edge: the edge of town by day: lawn, a wooden warning sign, a wall of tall pines behind the actors with one
dark path going in at x -5..5 (y -14 and beyond). Houses stand behind the camera."""
import math

import forest_kit as FK
import maze_kit as M
import sets_school as K
from sets import Batch, mat


def build(rng, lk):
    FK.ground()
    G = Batch("edge_ground")
    G.box((0, -32.0, 0.05), (6.0, 60.0, 0.1), mat("camp_path", "#8a6a48", 0.95))
    G.build()

    def ok(x, y):
        return y < -13 and not (abs(x) < 6.0 and y > -44)
    FK.pines(rng, 100, ok, 14.0, 74.0, name="edge_pines")
    FK.undergrowth(rng, lambda x, y: y < -9 and abs(x) > 6, 90, 10.0, 60.0)
    S = Batch("edge_sign")
    wood, dark = mat("edge_wood", "#b98550", 0.8), mat("edge_post", "#7a5230", 0.85)
    for x in (-10.6, -6.4):
        S.box((x, -11.0, 2.4), (0.4, 0.4, 4.8), dark)
    S.box((-8.5, -10.9, 4.0), (6.4, 0.35, 2.4), wood)
    S.build()
    K.text("KEEP OUT", (-8.5, -10.68, 3.6), 1.05, "#7f1d1d", emit=0.2)
    H = Batch("edge_town")
    M.houses(H, M.materials(lk), rng, [(-34, 6, 270, 1.1), (36, 4, 90, 1.0), (-36, 34, 270, 1.0), (38, 32, 90, 1.1),
                                       (-18, 60, 180, 1.1), (16, 62, 180, 1.2)], False)
    H.build()
    FK.fills(lk)
