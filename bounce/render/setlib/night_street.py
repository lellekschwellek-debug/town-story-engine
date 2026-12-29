"""night_street: a small-town street at night running toward the camera (saved set; metadata in night_street.json).

The road runs along y (x -7..7), pavements at x +-9.5, houses on both sides and one at the far end. Lamps are props, so the
power can go out: "street_lamp" / "street_lamp_off" at x +-9.4. With a day look the windows are dark. Pass
look "shadow_dusk" for the evening. Built for "Own Shadow"."""
import maze_kit as M
import sets_school as K
from sets import Batch, asphalt_mat, concrete_mat, grass_mat, mat, plane


def build(rng, lk):
    m = M.materials(lk)
    plane("ns_grass", -700, -700, 700, 700, 0.0, grass_mat("ns_lawn"))
    G = Batch("ns_ground")
    G.box((0, 0, 0.03), (14, 260, 0.06), asphalt_mat("ns_road"))
    for sx in (-1, 1):
        G.box((sx * 9.6, 0, 0.09), (5.0, 260, 0.18), concrete_mat("ns_walk"))
    G.build(shadows=False)
    L = Batch("ns_lines")
    white = mat("ns_white", "#c9ced8", 0.8)
    for y in range(-120, 60, 8):
        L.box((0, y, 0.065), (0.35, 3.6, 0.02), white)
    L.build(shadows=False)
    F = Batch("ns_houses")
    spots = [(sx * 21.0, y, 90 if sx > 0 else 270, 1.15) for sx in (-1, 1) for y in (-62, -44, -26, -8, 10, 28)]
    M.houses(F, m, rng, spots + [(0, -92, 0, 1.6), (-26, -96, 0, 1.4), (26, -96, 0, 1.4)], False)
    leaf, trunk = mat("ns_leaf", "#2f7a4b", 0.85), mat("ns_trunk", "#5e4028", 0.8)
    for sx in (-1, 1):
        for y in (-53, -35, -17, 19):
            K._round_tree(F, sx * 17.0, y, 0.9, leaf, trunk, rng)
        for y in range(-60, 40, 3):                                  # garden fences
            if y % 18 not in (9, 10, 11):
                F.box((sx * 12.8, y, 1.0), (0.2, 0.5, 2.0), white)
                F.box((sx * 12.8, y, 1.3), (0.14, 3.0, 0.25), white)
    F.build()
    if lk.get("blackout"):
        window_power(None)


def window_power(frame):
    """Every house window goes dark: at once (frame None) or from that frame on (prop "power_off" with "show")."""
    import bpy
    for m in bpy.data.materials:
        if m.name.startswith("mz_window") and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "EMISSION":
                    st = n.inputs["Strength"]
                    if frame is not None:
                        st.keyframe_insert("default_value", frame=max(0, frame - 1))
                    st.default_value = 0.02
                    if frame is not None:
                        st.keyframe_insert("default_value", frame=frame)
