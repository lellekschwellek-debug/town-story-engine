"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
class _Props(dict):
    """A name can carry an argument: PROPS["board@HELLO"] is PROPS["board"]."""

    def __missing__(self, k):
        if "@" in k:
            return self[k.split("@")[0]]
        raise KeyError(k)

    def get(self, k, d=None):
        return dict.get(self, str(k).split("@")[0], d)

    def __contains__(self, k):
        return dict.__contains__(self, str(k).split("@")[0])


PROPS = _Props({
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "family_photo": dict(size=(5.0, 0.5, 3.7)),
    "family_photo_extra": dict(size=(5.0, 0.5, 3.7)),
    "wall_clock":   dict(size=(3.4, 0.5, 3.4)),
    # the shadow kit; worn = (rig part, offset) pairs, put on with the verb "wear"
    "ground_shadow": dict(size=(4.2, 7.2, 0.1), fx=True, worn=[("root", (0, 0, 0))]),
    "ground_shadow_leo": dict(size=(4.2, 7.6, 0.1), fx=True, worn=[("root", (0, 0, 0))]),
    "wall_shadow":  dict(size=(4.2, 0.1, 5.6), fx=True),
    "wall_shadow_eyes": dict(size=(4.2, 0.1, 5.6), fx=True),
    "flashlight":   dict(size=(0.7, 1.4, 0.6), hand=True),
    "flashlight_off": dict(size=(0.7, 1.4, 0.6), hand=True),
    "backpack_light": dict(size=(1.8, 1.8, 2.4), worn=[("Torso", (0, 0, 0))]),
    "backpack_light_off": dict(size=(1.8, 1.8, 2.4), worn=[("Torso", (0, 0, 0))]),
    "backpack":     dict(size=(1.8, 1.8, 2.4), worn=[("Torso", (0, 0, 0))]),
    "lead_shoe":    dict(size=(1.3, 1.9, 1.1), worn=[("Left Leg", (0, 0, None)), ("Right Leg", (0, 0, None))]),
    "lead_shoes":   dict(size=(3.0, 1.9, 1.2)),
    "power_off":    dict(size=(0.1, 0.1, 0.1), fx=True),              # night_street: all windows go dark at "show"
    # the counter kit
    # curtain kit ("Never OPEN the Curtains")
    "curtain":      dict(size=(4.1, 0.5, 9.2), fx=True),
    "curtain_shade": dict(size=(4.0, 0.1, 8.4), fx=True),
    "pale_hand":    dict(size=(2.4, 1.0, 1.8), fx=True),
    "snowfall":     dict(size=(0.1, 0.1, 0.1), fx=True),
    "moving_box":   dict(size=(2.3, 2.0, 1.9)),
    "blanket_on":   dict(size=(5.5, 6.6, 1.3), fx=True),
    "sunbeam":      dict(size=(0.9, 0.1, 8.0), fx=True),
    "bed_clock":    dict(size=(2.4, 1.8, 3.8)),
    "road_sign":    dict(size=(7.0, 0.6, 9.5)),
    "church_tower": dict(size=(11.0, 11.0, 36.0), fx=True),
    "church_bell":  dict(size=(4.8, 4.8, 4.4), fx=True),
    # level kit ("The Secret LEVEL")
    "level_tag":    dict(size=(2.7, 0.2, 1.1), fx=True, worn=[("root", (0, 0, 0))]),
    "sys_window":   dict(size=(6.4, 0.2, 4.2), fx=True),
    "fireball":     dict(size=(1.3, 1.3, 1.4), hand=True),
    "armor":        dict(size=(3.8, 1.6, 4.0), worn=[("Torso", (0, 0, 0))]),
    "sword":        dict(size=(1.1, 4.2, 0.3), hand=True, grip=(0.0, 0.35, -1.9), hold_rot=(0.0, 0.0, 0.0)),
    "broom":        dict(size=(1.2, 0.5, 5.1), hand=True, grip=(0.0, -2.5, -1.7)),
    "trash_bag":    dict(size=(2.2, 2.0, 2.0)),
    "core_broken":  dict(size=(3.6, 2.2, 3.8), fx=True),
    "tv_big":       dict(size=(8.2, 0.5, 7.1), fx=True),
    "guild_gate":   dict(size=(19.0, 2.6, 13.0), fx=True),
    "skyline":      dict(size=(160.0, 20.0, 60.0), fx=True),
    "level_steps":  dict(size=(14.4, 3.4, 5.8), fx=True),
    "aura":         dict(size=(5.0, 5.0, 6.6), fx=True, worn=[("root", (0, 0, 0))]),
    "bruise":       dict(size=(1.0, 1.1, 1.6), worn=[("Left Arm", (0, 0, 0)), ("Right Arm", (0, 0, 0))]),
    "shockwave":    dict(size=(2.0, 0.2, 2.0), fx=True),
    "portal":       dict(size=(24.0, 2.0, 24.0), fx=True),
    # boss fight + vault kit ("The Secret LEVEL", part 2)
    "core_glow":    dict(size=(1.8, 1.8, 3.0), fx=True),
    "core_drink":   dict(size=(1.0, 1.0, 1.6), hand=True),
    "core_jar":     dict(size=(3.3, 3.2, 5.0)),
    "giant_claw":   dict(size=(9.0, 4.4, 10.0), fx=True),
    "boss_tail":    dict(size=(16.0, 3.5, 4.0), fx=True),
    "dust_cloud":   dict(size=(15.0, 6.0, 7.5), fx=True),
    "fire_wall":    dict(size=(16.0, 3.0, 7.5), fx=True),
    "dark_smoke":   dict(size=(5.0, 4.0, 14.0), fx=True),
    "embers":       dict(size=(0.1, 0.1, 0.1), fx=True),
    "fireflies":    dict(size=(0.1, 0.1, 0.1), fx=True),
    "tower_block":  dict(size=(8.0, 6.0, 18.0), fx=True),
    "tower_broken": dict(size=(9.0, 8.0, 11.0), fx=True),
    "rubble":       dict(size=(4.6, 3.6, 1.9)),
    "car":          dict(size=(9.8, 4.4, 3.8)),
    "spark_burst":  dict(size=(2.0, 2.0, 2.0), fx=True),
    "soot":         dict(size=(1.0, 1.1, 2.0), worn=[("Torso", (0.35, 0, 0)), ("Torso", (-0.4, 0, -0.2)), ("Left Arm", (0, 0, 0)), ("Right Arm", (0, 0, -0.2)),
                                                    ("Left Leg", (0, 0, 0)), ("Right Leg", (0, 0, -0.1))]),
    "gold_arrow":   dict(size=(2.8, 4.0, 0.2), fx=True),
    "town_hall":    dict(size=(30.0, 9.0, 24.0), fx=True),
    "secret_stairs": dict(size=(7.6, 6.0, 5.0), fx=True),
    # mirror kit ("Never BLINK First")
    "mirror_big":   dict(size=(7.1, 0.6, 8.8), fx=True),
    "mirror_covered": dict(size=(7.5, 1.1, 8.6)),
    "blanket_floor": dict(size=(4.0, 2.6, 0.8)),
    "board":        dict(size=(7.6, 1.0, 7.3)),
    "paper":        dict(size=(2.5, 0.1, 1.9), hand=True),
    "pencil":       dict(size=(0.2, 0.2, 1.5), hand=True),
    "counter":      dict(size=(1.1, 1.1, 1.4), worn=[("Left Arm", (0, 0, None))]),
    "sleeve_glow":  dict(size=(1.1, 1.1, 0.4), worn=[("Left Arm", (0, 0, None))]),
    "milk_glass":   dict(size=(0.8, 0.8, 1.15), hand=True),
    "veggies":      dict(size=(2.8, 2.8, 1.1)),
    "siren_pole":   dict(size=(2.6, 2.0, 8.2), fx=True),
    "siren_pole_on": dict(size=(2.6, 2.0, 8.2), fx=True),
    "doorway":      dict(size=(5.0, 1.9, 6.7), fx=True),
    "street_lamp":  dict(size=(1.5, 1.5, 10.8), fx=True),
    "street_lamp_off": dict(size=(1.5, 1.5, 10.8), fx=True),
    "cold_light":        dict(size=(0.1, 0.1, 0.1), fx=True),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # the forest (99 nights); fx = see-through effect, never blocks the camera
    "fire_pit":     dict(size=(4.4, 4.4, 1.0)),
    "flames":       dict(size=(2.0, 2.0, 3.2)),
    "flames_low":   dict(size=(1.0, 1.0, 1.6)),
    "smoke_puff":   dict(size=(1.8, 1.8, 0.6), fx=True),
    "night_light_moon": dict(size=(1.25, 0.8, 1.45), hand=True, grip=(0.0, 0.1, -1.6)),
    "pine_wall":    dict(size=(16.0, 8.0, 28.0)),
    "bush":         dict(size=(5.0, 2.4, 2.5)),
    "firewood":     dict(size=(2.7, 0.8, 1.3), hand=True),
    "tent":         dict(size=(6.4, 6.4, 4.6)),
    "rain":         dict(size=(26.0, 22.0, 36.0), fx=True),
    # pets ("Potato")
    "egg":          dict(size=(1.9, 1.9, 2.5)),
    "egg_cracked":  dict(size=(1.9, 1.9, 2.5)),
    "egg_shells":   dict(size=(3.6, 1.0, 0.8)),
    "potato":       dict(size=(2.6, 1.8, 1.7)),
    "rock":         dict(size=(1.7, 1.5, 1.4), hand=True),
    "pancakes":     dict(size=(2.0, 2.0, 1.05), hand=True),
    "pet_fence":    dict(size=(12.6, 0.3, 1.7)),
    "show_stage":   dict(size=(21.6, 1.6, 10.4), fx=True),
    "lightning":    dict(size=(2.4, 0.3, 26.0), fx=True),
    "flash":        dict(size=(0.1, 0.1, 0.1), fx=True),
})
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "night_kitchen": {"kitchen_table": (-3.4, -5.6, 3.4, -2.6, 2.8)},
    "family_table": {"dining_table": (-10.0, -8.5, 10.0, -4.7, 2.8)},
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "night_kitchen": {"chair": (0.0, -7.0, 0.0, 1.55)},
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "family_table": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "window_room": {"bed": (-5.9, -3.0, -60.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
