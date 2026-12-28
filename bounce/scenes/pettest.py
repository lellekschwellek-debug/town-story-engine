"""Pet check: every pet, egg and pet prop on the pet plaza. python bounce/run.py bounce/scenes/pettest.py --fps 24 --sheet-only --out <tmp>"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, propinfo  # noqa

ROWS = [[("pup", 0, 1), ("pup:sad", 0, 1), ("pup:lie", 0, 1), ("pup:glow", 0, 1)], [("cat", 0, 1), ("unicorn", 0, 1), ("dragon", 0, 1), ("snail", 0, 1)],
        [("pup", 60, 1), ("unicorn", -60, 1), ("dragon:#ef4444", 50, 1), ("cat:#8b95a7", -60, 1)]]
LIB = ["egg", "egg_cracked", "egg_shells", "potato", "rock", "pancakes"]


def build():
    S = anim.Scene("pettest", duration=6 / 24, set_name="pet_plaza")
    if os.environ.get("LOOK"):
        S.look = os.environ["LOOK"]
    kid = S.actor("red", avatar="red", x=-8.5, y=0, yaw=-8)
    for i, row in enumerate(ROWS):
        for j, (st, yaw, sc) in enumerate(row):
            x = -4.5 + j * 4.2
            k = [(0.0, x, 0.0, yaw, 0.0, 0.0), (0.3, x, 0.0, yaw, 0.0, 0.0)]
            vis = [[0.0, i == 0]] + ([[i / 24, True]] if i else []) + [[(i + 1) / 24, False]]
            S.props.append(dict(kind="turkey", pos=(x, 0, 0), yaw=yaw, scale=sc, path=k, style=st, vis=vis))
    for j, n in enumerate(LIB):
        S.props.append(dict(kind="lib", prop=n, name=n, pos=(-5.5 + j * 3, 0, 0), yaw=0, size=propinfo.size(n), vis=[[0.0, False], [3 / 24, True], [4 / 24, False]]))
    S.props.append(dict(kind="lib", prop="show_stage", name="stage", pos=(0, -7, 0), yaw=0, size=propinfo.size("show_stage"), vis=[[0.0, False], [4 / 24, True], [5 / 24, False]]))
    S.props.append(dict(kind="lib", prop="lightning", name="lightning", pos=(6, -40, 0), yaw=0, size=(2, 1, 26), vis=[[0.0, False], [4 / 24, True]]))
    box = dict(pos=(1.0, 0, 0), size=(15, 3, 6))
    for i in range(4):
        C.shot(S, i / 24, box, size="medium", height="chest", az=0, move="hold")
    C.shot(S, 4 / 24, dict(pos=(0, -4, 0), size=(22, 3, 11)), size="medium", height="chest", az=0, move="hold")
    C.shot(S, 5 / 24, kid, size="wide", height="chest", az=20, move="hold")
    return S
