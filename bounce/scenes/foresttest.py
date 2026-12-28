"""Forest check (99 nights): the Deer's poses at the campfire. SET=forest_camp LOOK=forest_night by default.
python bounce/run.py bounce/scenes/foresttest.py --fps 24 --sheet-only --out <tmp>"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, propinfo  # noqa

SC = 2.3
STYLES = [("deer", 0), ("deer", 0), ("deer:reach", 14), ("deer:sit:soft", 0), ("deer:sit:asleep:light", 0), ("eyes", 0)]


def lib(S, name, x, y, yaw=0, z=0.0):
    S.props.append(dict(kind="lib", prop=name, name=name, pos=(x, y, z), yaw=yaw, size=propinfo.size(name)))


def build():
    n = len(STYLES)
    S = anim.Scene("foresttest", duration=n / 24, set_name=os.environ.get("SET", "forest_camp"))
    if os.environ.get("LOOK"):
        S.look = os.environ["LOOK"]
    kid = S.actor("theo", avatar="theo", x=-3.6, y=2.0, yaw=-10)
    zoe = S.actor("zoe", avatar="zoe", x=3.6, y=2.0, yaw=10)
    kid.held = [["night_light_moon", 0.0, S.duration]]
    import act as A
    A.pose(kid, 0.0, {"rarm.swing": 88})
    lib(S, "fire_pit", 0, -3), lib(S, "flames", 0, -3), lib(S, "tent", 12, -8, -25), lib(S, "bush", -9, 1)
    if os.environ.get("RAIN"):
        lib(S, "rain", 0, 0)
    for k, (style, pitch) in enumerate(STYLES):
        t0 = k / 24
        vis = [[0.0, k == 0]] + ([[t0, True]] if k else []) + [[t0 + 1 / 24, False]]
        keys = [(0.0, 0.0, -13.0, 0.0, 9.0 if style == "eyes" else 0.0, -pitch), (S.duration + 0.1, 0.0, -13.0, 0.0, 9.0 if style == "eyes" else 0.0, -pitch)]
        S.props.append(dict(kind="turkey", pos=(0.0, -13.0, 0.0), yaw=0.0, scale=SC, path=keys, style=style, vis=vis))
    big = dict(pos=(0.0, -13.0, 0.0), size=(8.0, 6.0, 19.0))
    C.shot(S, 0 / 24, [kid, zoe], size="wide", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, big, size="medium", height="chest", az=0, move="hold")
    C.shot(S, 2 / 24, big, size="medium", height="chest", az=25, move="hold")
    C.shot(S, 3 / 24, dict(pos=(0.0, -13.0, 0.0), size=(8.0, 6.0, 13.0)), size="medium", height="chest", az=-15, move="hold")
    C.shot(S, 4 / 24, dict(pos=(0.0, -13.0, 0.0), size=(8.0, 6.0, 13.0)), size="medium", height="chest", az=15, move="hold")
    C.shot(S, 5 / 24, kid, size="medium", height="chest", az=10, move="hold")
    return S
