"""forest_camp: a dirt clearing deep in a pine forest (night by default). The campfire goes at (0, -3) as props
(fire_pit + flames). A path leaves at -y through a gap in the trees (x -6..6): the Deer comes in there, and two
"pine_wall" props slide across it when the forest closes. The camera side (+y) stays free of trees."""
import forest_kit as FK
import maze_kit as M
from sets import Batch, mat


def build(rng, lk):
    FK.ground()
    G = Batch("camp_ground")
    FK.dirt(G, 0.0, -1.0, 13.5)
    G.box((0, -45.0, 0.04), (7.0, 70.0, 0.08), mat("camp_path", "#8a6a48", 0.95))
    G.build()

    def ok(x, y):
        if y < 0 and abs(x) < 7.5:
            return False                                # the path
        if y > 0 and abs(x) < 11 + 0.42 * y:
            return False                                # the camera side
        return True
    FK.pines(rng, 95, ok, 18.0, 78.0)
    FK.undergrowth(rng, ok, 80)
    L = Batch("camp_logs")
    bark, ring = mat("camp_bark", "#6b452b", 0.9), mat("camp_ring", "#d9b382", 0.8)
    for (x, y, yaw) in ((-10.5, -4.0, 70), (10.5, -4.0, -70)):
        L.box((x, y, 0.7), (5.0, 1.4, 1.4), bark, yaw)
        L.box((x, y, 0.7), (5.08, 1.1, 1.1), ring, yaw)
    L.build()
    if not lk.get("night"):                             # the way home, far down the path (lost in the dark at night)
        H = Batch("camp_town")
        M.houses(H, M.materials(lk), rng, [(0, -88, 0, 1.3), (-22, -96, 0, 1.2), (22, -96, 0, 1.2)], False)
        H.build()
    FK.fills(lk)
