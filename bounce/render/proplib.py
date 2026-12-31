"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


# ------------------------------------------------------------------ the forest (99 nights)

def _light(k, loc, color, energy, radius=0.6):
    """A point light that belongs to the prop (moves, shows and hides with it)."""
    L = bpy.data.lights.new(k.name + "_light", "POINT")
    L.energy, L.color, L.shadow_soft_size = energy, S.hexcol(color)[:3], radius
    L.use_shadow = False                               # soft shadows from close lights are grainy at low samples
    ob = bpy.data.objects.new(k.name + "_light", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location = k.root, loc


def fire_pit(k):
    """Ring of stones with crossed logs (the flames are their own prop, so the fire can shrink and go out)."""
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.box((0.95, 0.75, 0.6), (math.cos(a) * 1.75, math.sin(a) * 1.75, 0.28), "#8d9196" if i % 2 else "#a4a8ad",
              rot=(0, 0, math.degrees(a) + 90), rough=0.9, bevel=0.15)
    k.cyl(1.45, 0.12, (0, 0, 0.08), "#2b2522", rough=0.95)
    for i in range(4):
        k.cyl(0.26, 2.4, (0, 0, 0.5), "#6b452b", rot=(68, 0, i * 45 + 12), sides=10, rough=0.9)


def _flames(k, s, energy):
    for (x, y, r, h, c, e) in ((0, 0, 1.0, 2.9, "#ff6a1a", 3.0), (0.5, 0.15, 0.6, 1.9, "#ff8a1f", 3.2),
                               (-0.5, -0.1, 0.62, 2.1, "#ff7a1a", 3.2), (0.05, 0.35, 0.62, 2.0, "#ffc02e", 4.5),
                               (0.0, 0.5, 0.34, 1.2, "#fff0a0", 6.0)):
        k.cyl(r * s, h * s, (x * s, y * s, 0.35 + h * s / 2), c, r2=0.0, sides=7, emit=e, bevel=0.0)
    _light(k, (0, 0.2, 1.2 + 1.8 * s), "#ff9a45", energy, 0.9)


def flames(k):
    _flames(k, 1.0, 1500.0)


def flames_low(k):
    _flames(k, 0.42, 420.0)


def smoke_puff(k):
    """What is left when the fire dies: a few glowing embers."""
    for (x, y) in ((0.4, 0.5), (-0.5, 0.6), (0.1, 0.9), (-0.9, 0.1), (0.9, 0.0)):
        k.box((0.3, 0.2, 0.12), (x, y, 0.62), "#ff5a1a", emit=2.5, bevel=0.02)


def night_light_moon(k):
    """A chunky moon night light with a real warm glow (hold it up, or stand it on the floor)."""
    k.cyl(0.42, 0.22, (0, 0, 0.11), "#f8fafc", sides=20)
    k.sphere(0.62, (0, 0, 0.8), "#ffe27a", scale=(1, 0.6, 1), emit=3.6)
    for (x, z, r) in ((0.22, 1.0, 0.13), (-0.2, 0.72, 0.17), (0.12, 0.5, 0.1)):
        k.sphere(r, (x, 0.32, z), "#ffc94d", scale=(1, 0.4, 1), emit=2.2)
    _light(k, (0, 0.9, 0.9), "#ffd887", 620.0, 0.5)


def pine_wall(k):
    """Three huge pines shoulder to shoulder: slides across the path when the forest closes."""
    for (x, y, s) in ((-3.2, 0.6, 2.7), (0.4, -0.6, 3.1), (3.6, 0.5, 2.6)):
        k.cyl(0.45 * s, 2.2 * s, (x, y, 1.1 * s), "#6b452b", sides=8, rough=0.9)
        for i, (r, z0, h) in enumerate(((2.0, 1.4, 4.2), (1.65, 3.7, 3.8), (1.2, 5.8, 3.6))):
            k.cyl(r * s, h * s, (x, y, (z0 + h / 2) * s), "#2f6b48" if s > 3 else "#3b7d4c", r2=0.0, sides=8, rough=0.85,
                  bevel=0.0)


def bush(k):
    for (x, y, r, z) in ((0, 0, 1.5, 1.1), (1.4, 0.1, 1.15, 0.9), (-1.4, 0.1, 1.2, 0.9), (0.7, 0.6, 1.0, 0.7),
                         (-0.7, 0.6, 1.0, 0.7)):
        k.sphere(r, (x, y, z), "#3f8f45", scale=(1, 0.75, 0.95), rough=0.9)
    for (x, z) in ((-1.2, 1.4), (0.2, 1.7), (1.3, 1.2), (0.6, 0.8), (-0.4, 0.9)):
        k.sphere(0.16, (x, 1.25, z), "#e23b3b", rough=0.4)


def firewood(k):
    """An armful of logs."""
    for (x, z) in ((-0.36, 0.3), (0.36, 0.3), (0, 0.88)):
        k.cyl(0.33, 2.6, (x, 0, z), "#6b452b", rot=(0, 90, 0), sides=12, rough=0.9)
        for sx in (-1, 1):
            k.cyl(0.25, 0.06, (x + sx * 1.31, 0, z), "#d9b382", rot=(0, 90, 0), sides=12, rough=0.8)


def tent(k):
    """A simple A-frame tent, open at the front (+y)."""
    for sx in (-1, 1):
        k.box((0.14, 6.0, 5.2), (sx * 1.55, 0, 2.1), "#ff8c42" if sx > 0 else "#f6772b", rot=(0, -sx * 37, 0), rough=0.8,
              bevel=0.02)
    k.box((5.4, 5.6, 0.12), (0, 0, 0.06), "#ffd166", rough=0.9, bevel=0.0)
    k.cyl(0.1, 6.6, (0, 0, 4.2), "#7a5230", rot=(90, 0, 0), sides=8)
    for y in (-2.9, 2.9):
        k.cyl(0.09, 4.4, (0, y, 2.2), "#7a5230", sides=8)


def rain(k):
    """Falling streaks, 26 x 22 studs and 36 high, repeating every 12 studs: move z from 12 to 0 in a loop."""
    r = random.Random(5)
    bm = bmesh.new()
    for _ in range(170):
        x, y, z = r.uniform(-13, 13), r.uniform(-14, 3.5), r.uniform(0, 12)
        for j in range(-1, 3):
            m = bmesh.ops.create_cube(bm, size=1.0)["verts"]
            bmesh.ops.scale(bm, vec=(0.04, 0.04, 1.3), verts=m)
            bmesh.ops.translate(bm, vec=(x, y, z + 12 * j), verts=m)
    k._ob(bm, "#b9d4f5", (0, 0, 0), (0, 0, 0), 0.4, 0.55, 0.0, False).visible_shadow = False


# ------------------------------------------------------------------ pets ("Potato", 2026-12-28)

def egg(k, crack=False):
    """A big spotted pet egg on a little straw ring."""
    k.torus(0.72, 0.2, (0, 0, 0.18), "#d9a94e", rough=0.9)
    k.sphere(1.0, (0, 0, 1.3), "#fff4e0", scale=(0.88, 0.88, 1.2), rough=0.35)
    for (a, z, r, c) in ((80, 1.2, 0.26, "#60a5fa"), (45, 1.85, 0.2, "#f472b6"), (120, 1.9, 0.22, "#facc15"), (30, 0.9, 0.2, "#4ade80"),
                         (150, 1.1, 0.2, "#f472b6"), (100, 0.6, 0.18, "#facc15"), (200, 1.5, 0.25, "#60a5fa"), (340, 1.5, 0.25, "#facc15")):
        R = 0.86 * math.sqrt(max(0.05, 1 - ((z - 1.3) / 1.2) ** 2))
        k.sphere(r, (math.cos(math.radians(a)) * R, math.sin(math.radians(a)) * R, z), c, scale=(1, 1, 1), rough=0.4)
    if crack:
        for (x, z, r) in ((-0.5, 1.55, 40), (-0.25, 1.5, -40), (0.0, 1.55, 40), (0.25, 1.5, -40), (0.5, 1.55, 40)):
            k.box((0.4, 0.1, 0.1), (x, 0.93 - abs(x) * 0.42, z), "#3b2a1a", rot=(0, r, 0), bevel=0.0)


def egg_cracked(k):
    egg(k, True)


def egg_shells(k):
    """The two broken halves after hatching."""
    for sx, rz in ((-1, 60), (1, -60)):
        for i in range(6):
            a = math.radians(i * 60)
            k.box((0.55, 0.1, 0.62 + 0.18 * (i % 2)), (sx * 1.35 + math.cos(a) * 0.42, math.sin(a) * 0.42, 0.34), "#fff4e0" if i % 3 else "#60a5fa",
                  rot=(0, 0, math.degrees(a) + 90), bevel=0.03)


def potato(k):
    """An actual potato."""
    k.sphere(1.0, (0, 0, 0.8), "#cc955c", scale=(1.25, 0.9, 0.82), rough=0.85)
    k.sphere(0.72, (0.55, 0.05, 1.0), "#cc955c", rough=0.85)
    for (x, y, z) in ((0.3, 0.86, 0.9), (-0.55, 0.78, 0.7), (-0.2, 0.7, 1.25), (0.9, 0.65, 0.75)):
        k.sphere(0.11, (x, y, z), "#7a4f2a", scale=(1.3, 0.6, 0.8), rough=0.9)


def rock(k):
    """Just a rock."""
    k.box((1.6, 1.3, 1.1), (0, 0, 0.55), "#8d9196", rot=(4, -6, 18), rough=0.95, bevel=0.3)
    k.box((0.9, 0.9, 0.7), (0.4, 0.2, 1.0), "#a4a8ad", rot=(12, 10, 40), rough=0.95, bevel=0.22)


def pancakes(k):
    """A plate with a stack of pancakes, butter and syrup."""
    k.cyl(1.0, 0.1, (0, 0, 0.05), "#f8fafc", rough=0.3)
    for i in range(4):
        k.cyl(0.78, 0.17, (0.04 * (-1) ** i, 0.03 * (-1) ** (i // 2), 0.2 + i * 0.18), "#e0a052" if i % 2 else "#cf8a3c", rough=0.7, bevel=0.06)
    k.cyl(0.55, 0.05, (0, 0, 0.86), "#8a4a12", rough=0.15)
    for a in (20, 140, 250):
        k.box((0.16, 0.1, 0.55), (math.cos(math.radians(a)) * 0.78, math.sin(math.radians(a)) * 0.78, 0.6), "#8a4a12", rot=(0, 0, a + 90), rough=0.15)
    k.box((0.3, 0.3, 0.16), (0, 0, 0.95), "#ffe98a", rot=(0, 0, 20), rough=0.4)


def pet_fence(k):
    """A low picket fence, 12 wide."""
    for i in range(13):
        k.box((0.55, 0.16, 1.7), (-6 + i, 0, 0.85), "#ffffff", rough=0.6, bevel=0.05)
    for z in (0.5, 1.3):
        k.box((12.6, 0.14, 0.24), (0, -0.14, z), "#f1f5f9", rough=0.6)


def show_stage(k):
    """Pet show backdrop: red curtains, a gold arch with bulbs and a red carpet that runs to the front."""
    for i in range(16):
        k.cyl(0.65, 9.0, (-9 + i * 1.2, 0, 4.5), "#c81e3a" if i % 2 else "#a81531", sides=12, rough=0.8)
    k.box((21.0, 0.9, 2.2), (0, 0.5, 9.4), "#facc15", rough=0.4, bevel=0.2)
    for sx in (-1, 1):
        k.box((1.2, 1.2, 10.4), (sx * 10.2, 0.4, 5.2), "#facc15", rough=0.4, bevel=0.15)
    for i in range(17):
        k.sphere(0.24, (-9.6 + i * 1.2, 1.05, 8.55), "#fff3b0", emit=3.0)
    k.box((15.0, 17.0, 0.08), (0, 9.0, 0.1), "#c81e3a", rough=0.9, bevel=0.0)


def lightning(k):
    """A bolt with a blinding cold light: show it for a tenth of a second."""
    pts = [(0, 26), (-1.6, 20), (0.6, 18.5), (-1.2, 12), (0.8, 10.8), (-0.4, 5)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        k.box((0.45, 0.2, L + 0.3), ((x0 + x1) / 2, 0, (z0 + z1) / 2), "#eaf2ff", rot=(0, math.degrees(math.atan2(x1 - x0, z1 - z0)), 0), emit=14.0, bevel=0.0)


def flash(k):
    """Only the light of a lightning flash (indoors)."""
    _light(k, (0, 0, 0), "#cfe0ff", 5200.0, 2.0)


# ------------------------------------------------------------------ horror kit (one too many)

def _family_photo(k, extra):
    """Big framed family picture for a wall (faces +y): mom, dad, two kids, and maybe one too many."""
    k.box((5.0, 0.3, 3.7), (0, 0, 1.85), "#6b3f1d", bevel=0.08)
    k.box((4.4, 0.12, 3.1), (0, 0.14, 1.85), "#8fa6b5", bevel=0.0)
    ppl = [(1.7, 1.5, "#f59e0b", "#5b3a22"), (0.87, 1.65, "#2563eb", "#2b1b12"), (0.04, 1.0, "#f472b6", "#1f1410"), (-0.78, 1.1, "#dc2626", "#7f1d1d")]
    if extra:
        ppl.append((-1.62, 1.3, "#eab308", "#111111"))
    for i, (x, h, shirt, hair) in enumerate(ppl):
        k.box((0.76, 0.06, h), (x, 0.22, 0.32 + h / 2), shirt, bevel=0.0)
        z = 0.32 + h + 0.3
        k.box((0.6, 0.08, 0.6), (x, 0.24, z), "#e8b98f" if i != 4 else "#8a5a3a", bevel=0.03)
        k.box((0.68, 0.1, 0.2), (x, 0.24, z + 0.34), hair, bevel=0.02)
        for dx in (-0.1, 0.1):
            k.box((0.07, 0.03, 0.09), (x + dx, 0.3, z + 0.05), "#111111" if i != 4 else "#ffffff", bevel=0.0, emit=0.0 if i != 4 else 1.5)
        k.box((0.2 if i != 4 else 0.38, 0.03, 0.05 if i != 4 else 0.1), (x, 0.3, z - 0.1), "#111111" if i != 4 else "#ffffff", bevel=0.0)


def family_photo(k):
    _family_photo(k, False)


def family_photo_extra(k):
    _family_photo(k, True)


def wall_clock(k):
    """Round wall clock at midnight (faces +y)."""
    k.cyl(1.7, 0.3, (0, 0, 1.7), "#4a2c17", rot=(90, 0, 0), sides=32)
    k.cyl(1.45, 0.1, (0, 0.15, 1.7), "#f7f1e1", rot=(90, 0, 0), sides=32)
    for i in range(12):
        a = math.radians(i * 30)
        k.box((0.1, 0.05, 0.3), (math.sin(a) * 1.2, 0.22, 1.7 + math.cos(a) * 1.2), "#1f2937", rot=(0, i * 30, 0), bevel=0.0)
    k.box((0.16, 0.06, 0.8), (0.05, 0.25, 2.05), "#111111", rot=(0, 3, 0), bevel=0.0)
    k.box((0.1, 0.06, 1.15), (-0.03, 0.28, 2.2), "#b91c1c", rot=(0, -2, 0), bevel=0.0)
    k.cyl(0.13, 0.12, (0, 0.28, 1.7), "#111111", rot=(90, 0, 0), sides=16)


def cold_light(k):
    """Invisible pale light (put it in front of a face in a dark scene)."""
    _light(k, (0, 0, 0), "#bcd0ff", 190.0, 1.2)


# ---- the shadow kit ("Own Shadow", 2026-12-29)
def _dark(ob, color="#04060c"):
    if color not in _MATS:
        _MATS[color] = S.emit_mat("prop_shadow_black", color, 1.0)
    ob.data.materials[0] = _MATS[color]
    ob.visible_shadow = False
    return ob


def _silhouette(k, flat, stretch=1.0, ears=False, arms=14):
    """Flat black R6 outline. flat: lies on the floor, feet at the origin, head toward +y; else upright, facing +y."""
    parts = [((0.92, 2.0), (-0.5, 1.0), 0), ((0.92, 2.0), (0.5, 1.0), 0), ((2.0, 2.1), (0, 3.0), 0),
             ((0.9, 2.0), (-1.62, 2.95), -arms), ((0.9, 2.0), (1.62, 2.95), arms), ((1.5, 1.3), (0, 4.6), 0)]
    if ears:
        parts += [((0.42, 0.42), (-0.52, 5.32), 45), ((0.42, 0.42), (0.52, 5.32), 45), ((1.7, 0.35), (0, 4.95), 0)]
    for i, ((w, h), (x, z), r) in enumerate(parts):
        if flat:
            _dark(k.box((w, h * stretch, 0.02), (x, z * stretch, 0.09 + i * 0.002), "#000000", rot=(0, 0, r), bevel=0))
        else:
            _dark(k.box((w, 0.03, h), (x, i * 0.003, z), "#000000", rot=(0, r, 0), bevel=0))


def ground_shadow(k):
    _silhouette(k, True, 1.35)


def ground_shadow_leo(k):
    _silhouette(k, True, 1.35, ears=True)


def wall_shadow(k):
    """One big upright shadow for a wall (faces +y)."""
    _silhouette(k, False, ears=True, arms=10)


def wall_shadow_eyes(k):
    wall_shadow(k)
    for x in (-0.3, 0.3):
        ob = k.box((0.3, 0.03, 0.2), (x, 0.06, 4.65), "#ffffff", bevel=0)
        ob.data.materials[0] = S.emit_mat("shadow_eye", "#ffffff", 3.0)


def _flashlight(k, on):
    k.cyl(0.2, 1.0, (0, 0, 0.3), "#facc15", rot=(-90, 0, 0), sides=16)
    k.cyl(0.24, 0.45, (0, 0.65, 0.3), "#1f2937", rot=(-90, 0, 0), r2=0.38, sides=16)
    k.cyl(0.32, 0.06, (0, 0.9, 0.3), "#fff7d6" if on else "#59606b", rot=(-90, 0, 0), sides=16, emit=2.2 if on else 0.0)
    if on:
        c = k.cyl(0.32, 3.6, (0, 2.7, 0.3), "#fff2b8", rot=(-90, 0, 0), r2=1.0, sides=24, bevel=0)
        c.data.materials[0] = S.emit_mat("flash_beam", "#fff2b8", 1.0, 0.07)
        c.visible_shadow = False
        _light(k, (0, 3.6, 0.9), "#ffe9b0", 170.0, 0.6)


def flashlight(k):
    _flashlight(k, True)


def flashlight_off(k):
    _flashlight(k, False)


def _backpack(k, lamp):
    """Worn on the torso: blue backpack, straps on the chest, a small flashlight clipped on the shoulder."""
    k.box((1.7, 0.8, 1.9), (0, -0.95, 0.0), "#2563eb", rough=0.8, bevel=0.2)
    k.box((1.2, 0.3, 0.8), (0, -1.45, -0.35), "#1d4ed8", rough=0.8, bevel=0.1)
    for x in (-0.68, 0.68):
        k.box((0.28, 0.08, 1.9), (x, 0.55, 0.05), "#1e40af", rough=0.8, bevel=0.03)
        k.box((0.28, 1.2, 0.08), (x, 0.0, 1.03), "#1e40af", rough=0.8, bevel=0.03)
    if lamp is None:
        return
    k.cyl(0.17, 0.85, (0.85, 0.35, 1.25), "#facc15", rot=(-90, 0, 0), sides=14)
    k.cyl(0.18, 0.3, (0.85, 0.85, 1.25), "#1f2937", rot=(-90, 0, 0), r2=0.3, sides=14)
    k.cyl(0.24, 0.05, (0.85, 1.02, 1.25), "#ffe9a8" if lamp else "#59606b", rot=(-90, 0, 0), sides=14, emit=1.1 if lamp else 0.0)
    if lamp:
        _light(k, (0.85, 2.6, 1.0), "#ffe9b0", 25.0, 0.4)


def backpack_light(k):
    _backpack(k, True)


def backpack_light_off(k):
    _backpack(k, False)


def backpack(k):
    _backpack(k, None)


def lead_shoe(k):
    k.box((1.25, 1.75, 0.7), (0, 0.2, 0.35), "#7d8791", rough=0.35, bevel=0.12)
    k.box((1.35, 1.9, 0.22), (0, 0.2, 0.11), "#59616b", rough=0.4, bevel=0.05)
    k.box((1.12, 1.0, 0.5), (0, -0.1, 0.85), "#7d8791", rough=0.35, bevel=0.1)
    for y in (0.25, 0.55):
        k.box((0.9, 0.12, 0.08), (0, y, 0.75), "#e5e7eb", bevel=0.02)


def lead_shoes(k):
    """An empty pair standing on the ground, 'Pb' plates on the toes."""
    for x in (-0.85, 0.85):
        k.box((1.25, 1.75, 0.7), (x, 0.2, 0.35), "#7d8791", rough=0.35, bevel=0.12)
        k.box((1.35, 1.9, 0.22), (x, 0.2, 0.11), "#59616b", rough=0.4, bevel=0.05)
        for (dx, dy, w, d) in ((0, 0.35, 1.12, 0.2), (0, -0.55, 1.12, 0.2), (-0.46, -0.1, 0.2, 1.0), (0.46, -0.1, 0.2, 1.0)):
            k.box((w, d, 0.55), (x + dx, dy, 0.9), "#7d8791", rough=0.35, bevel=0.05)
        k.box((0.72, 0.62, 0.05), (x, -0.1, 0.72), "#0b0d12", bevel=0)
        k.box((0.9, 0.12, 0.08), (x, 0.65, 0.75), "#e5e7eb", bevel=0.02)


def _street_lamp(k, on):
    k.cyl(0.45, 0.5, (0, 0, 0.25), "#1f2937", sides=12)
    k.cyl(0.16, 9.0, (0, 0, 4.7), "#273142", sides=10, bevel=0)
    k.box((1.3, 1.3, 0.25), (0, 0, 9.2), "#1f2937")
    k.box((0.95, 0.95, 1.2), (0, 0, 9.9), "#ffd27a" if on else "#2b3340", emit=5.0 if on else 0.0)
    k.box((1.5, 1.5, 0.3), (0, 0, 10.6), "#1f2937")
    if on:
        _light(k, (0, 0, 7.6), "#ffc56b", 900.0, 0.8)


def doorway(k):
    """A front door niche standing against a wall (faces +y): frame and black night. Hang a "door_leaf" at [-1.85, 1.75, 0]."""
    k.box((4.0, 0.1, 6.2), (0, 0.1, 3.1), "#0a1226", rough=1.0, bevel=0)
    for x in (-2.25, 2.25):
        k.box((0.5, 1.9, 6.4), (x, 0.95, 3.2), "#d8d3c4", bevel=0.04)
    k.box((5.0, 1.9, 0.5), (0, 0.95, 6.45), "#d8d3c4", bevel=0.04)


def street_lamp(k):
    _street_lamp(k, True)


def street_lamp_off(k):
    _street_lamp(k, False)


# ---- the counter kit ("The Lie COUNTER", 2026-12-29)
_SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
        "8": "abcdefg", "9": "abcdfg"}


def counter(k, arg=""):
    """Worn on the left wrist: "counter@07#e8b48f#2563eb" = red number (or "blank", "v1" / "v2" = black veins, thin and
    swollen), skin colour, optional colour of a pulled-up sleeve. Reads the right way round when the arm is lifted sideways."""
    a = (arg or "blank").split("#")
    what, skin, cuff = a[0], "#" + (a[1] if len(a) > 1 else "f2c6a0"), a[2] if len(a) > 2 else None
    k.box((1.05, 1.05, 1.06), (0, 0, 0.55), skin, rough=0.6, bevel=0.03)
    if cuff:
        for z in (1.12, 1.3):
            k.box((1.2, 1.2, 0.2), (0, 0, z), "#" + cuff, rough=0.85, bevel=0.07)

    def put(face, r, u, w, h, color, d=0.03, emit=0.0, rot=0.0):
        """A flat box on the front or outer side of the arm; r / u = right / up as read."""
        if face == "front":
            ob = k.box((h, d, w), (-u, 0.53, 0.55 - r), color, rot=(0, rot, 0), emit=emit, bevel=0)
        else:
            ob = k.box((d, h, w), (-0.53, u, 0.55 + r), color, rot=(rot, 0, 0), emit=emit, bevel=0)
        ob.visible_shadow = False
        return ob
    for face in ("front", "outer"):
        if what.isdigit():
            put(face, 0, 0, 0.98, 0.8, "#1c0507")
            for i, ch in enumerate(what[-2:].rjust(2, "0")):
                c, W, H, t = (-0.24, 0.24)[i], 0.32, 0.58, 0.09
                for g in _SEG[ch]:
                    r, u, w, h = {"a": (0, H / 2, W, t), "g": (0, 0, W, t), "d": (0, -H / 2, W, t),
                                  "b": (W / 2, H / 4, t, H / 2), "c": (W / 2, -H / 4, t, H / 2),
                                  "f": (-W / 2, H / 4, t, H / 2), "e": (-W / 2, -H / 4, t, H / 2)}[g]
                    put(face, c + r, u, w, h, "#ff1a24", d=0.07, emit=3.2)
        elif what[0] == "v":
            f = 1.0 if what == "v1" else 1.75
            for (r0, u0, r1, u1, w) in ((-.52, .05, -.22, -.08, .075), (-.22, -.08, .08, .1, .07), (.08, .1, .5, 0, .055),
                                        (-.22, -.08, .02, -.34, .05), (.02, -.34, .34, -.4, .035), (.08, .1, .3, .36, .05),
                                        (-.4, 0, -.2, .3, .045), (-.2, .3, .02, .42, .03), (.3, .05, .48, -.2, .035)):
                L = math.hypot(r1 - r0, u1 - u0) + 0.04
                an = math.degrees(math.atan2(u1 - u0, r1 - r0))
                put(face, (r0 + r1) / 2, (u0 + u1) / 2, L, w * f, "#07060a", d=0.03 * f, rot=-an if face == "front" else an)


def sleeve_glow(k):
    """Something red lights up under the left sleeve."""
    k.box((1.09, 1.09, 0.1), (0, 0, 0.3), "#ff1a24", emit=3.5, bevel=0)
    _light(k, (-0.2, 1.0, 0.2), "#ff2a30", 14.0, 0.3)


def milk_glass(k):
    k.cyl(0.36, 1.15, (0, 0, 0.58), "#8fa6b4", r2=0.42, sides=20, rough=0.1)
    k.cyl(0.385, 0.9, (0, 0, 0.5), "#cfc8ba", r2=0.425, sides=20, rough=0.4)
    k.cyl(0.4, 0.05, (0, 0, 1.0), "#d8d2c6", sides=20, rough=0.4)


def veggies(k):
    """A plate full of broccoli, carrots and peas."""
    k.cyl(1.25, 0.14, (0, 0, 0.07), "#ffffff", r2=1.4, sides=28, rough=0.25)
    for (x, y, r) in ((-0.55, 0.25, 0.36), (0.1, -0.4, 0.42), (-0.35, -0.55, 0.3)):
        k.cyl(0.15, 0.45, (x, y, 0.35), "#9ccc65", sides=10)
        for (dx, dy, dz) in ((0, 0, 0.62), (-0.24, 0.05, 0.52), (0.22, 0.1, 0.52), (0.02, 0.22, 0.5), (0, -0.2, 0.5)):
            k.sphere(r * 0.72, (x + dx, y + dy, 0.2 + dz), "#2e8b3d", rough=0.95)
    for (x, y, a) in ((0.65, 0.45, 30), (0.75, 0.05, -20), (0.35, 0.65, 70)):
        k.cyl(0.16, 0.8, (x, y, 0.3), "#ff8a1f", rot=(90, 0, a), r2=0.07, sides=12)
    for i in range(9):
        k.sphere(0.1, (0.55 + 0.16 * (i % 3), -0.65 + 0.16 * (i // 3), 0.2), "#7ed957")


def siren_pole(k, on=False):
    """The town siren: a tall pole with two loudspeaker horns and a red beacon."""
    k.cyl(0.4, 0.5, (0, 0, 0.25), "#374151", sides=12)
    k.cyl(0.17, 7.2, (0, 0, 3.8), "#6b7280", sides=12, bevel=0)
    for d in (-1, 1):
        k.cyl(0.2, 1.3, (d * 0.75, 0.45, 7.0), "#e5e7eb", rot=(-90, 0, -d * 28), r2=0.75, sides=20)
    k.box((1.1, 0.7, 0.5), (0, 0, 7.0), "#374151")
    k.cyl(0.42, 0.7, (0, 0, 7.85), "#ff1a1a" if on else "#7f1d1d", r2=0.34, sides=18, emit=5.0 if on else 0.0)
    if on:
        _light(k, (0, 1.6, 7.6), "#ff2020", 900.0, 0.8)


def siren_pole_on(k):
    siren_pole(k, True)


# ---- the mirror kit ("Never BLINK First", 2026-12-30)
def _kit_text(k, body, loc, size, color, flip=False, rot=(90, 0, 180), emit=0.0):
    import sets_school
    t = sets_school.text(body, loc, size, color, rot=tuple(math.radians(a) for a in rot), extrude=0.01, emit=emit)
    if flip:
        t.scale.x = -1
    t.parent = k.root
    return t


def _mirror_frame(k):
    for x in (-3.25, 3.25):
        k.box((0.6, 0.5, 8.0), (x, 0.0, 4.0), "#c9962f", rough=0.35, bevel=0.1)
        k.sphere(0.45, (x, 0.0, 8.1), "#e0b04a", rough=0.3)
    k.box((7.1, 0.5, 0.6), (0, 0, 0.3), "#c9962f", rough=0.35, bevel=0.1)
    k.box((7.1, 0.5, 0.6), (0, 0, 7.75), "#c9962f", rough=0.35, bevel=0.1)
    k.sphere(0.6, (0, 0.05, 8.2), "#e0b04a", scale=(1.6, 0.6, 1), rough=0.3)


def mirror_big(k, arg=""):
    """A tall golden mirror (front +y). The reflection is a real character standing in the room behind the glass:
    0.5 to 3 studs behind the frame, facing out. "mirror_big@2.6" = a shallow room behind it (default 5.2 deep)."""
    dp = float(arg or 5.2)
    _mirror_frame(k)
    glass = dict(rough=1.0, bevel=0)
    k.box((9.4, 0.1, 8.6), (0, -dp, 4.2), "#7fa9c9", emit=0.28, **glass)
    for x in (-4.7, 4.7):
        k.box((0.1, dp, 8.6), (x, -dp / 2, 4.2), "#5f88aa", emit=0.2, **glass)
    k.box((9.4, dp, 0.1), (0, -dp / 2, 8.5), "#8fb6d2", emit=0.25, **glass)
    k.box((9.4, dp, 0.08), (0, -dp / 2, 0.04), "#43657f", emit=0.1, **glass)
    for x in (-3.95, 3.95):                                                      # hides the room's edges beside the frame
        k.box((1.5, 0.1, 8.6), (x, -0.3, 4.2), "#2c2036", rough=0.9, bevel=0)
    for (x, z, L) in ((-1.9, 6.4, 1.7), (-1.45, 6.15, 1.0)):                     # two shine lines on the glass
        ob = k.box((0.1, 0.02, L), (x, 0.0, z), "#e8f6ff", rot=(0, 38, 0), emit=1.0, bevel=0)
        ob.visible_shadow = False
    _light(k, (0, -0.8, 7.2), "#bfe2ff", 95.0, 0.8)


def mirror_covered(k):
    """The same mirror under a teal blanket."""
    _mirror_frame(k)
    for i in range(9):
        k.box((0.86, 0.3 + 0.12 * (i % 2), 7.3), (-3.2 + 0.8 * i, 0.42, 4.7), ("#1c6670", "#237c86")[i % 2], rough=0.95, bevel=0.14)
    k.box((7.5, 1.1, 0.3), (0, 0.1, 8.35), "#237c86", rough=0.95, bevel=0.12)


def blanket_floor(k):
    """The blanket, fallen on the floor."""
    for (x, y, sx, sy, a, c) in ((0, 0, 3.6, 2.0, 8, "#1c6670"), (-0.8, 0.4, 2.4, 1.4, -24, "#237c86"), (0.9, -0.3, 2.2, 1.3, 32, "#237c86"),
                                 (0.1, 0.1, 1.5, 1.1, -10, "#2b8f99")):
        k.box((sx, sy, 0.5), (x, y, 0.22 + 0.12 * abs(a) / 10), c, rot=(0, 0, a), rough=0.95, bevel=0.24)


def board(k, arg=""):
    """A school blackboard on a stand (front +y): "board@HELLO|KIDS". A leading ! writes it like in a mirror."""
    flip = arg.startswith("!")
    k.box((7.6, 0.3, 4.6), (0, 0, 5.0), "#8a5a34", rough=0.6)
    k.box((7.0, 0.1, 4.0), (0, 0.16, 5.0), "#1f4a3a", rough=0.9, bevel=0)
    for x in (-3.0, 3.0):
        k.box((0.35, 0.35, 2.8), (x, -0.1, 1.4), "#8a5a34")
        k.box((0.35, 2.0, 0.3), (x, 0, 0.15), "#8a5a34")
    k.box((7.0, 0.5, 0.15), (0, 0.35, 2.85), "#8a5a34")
    lines = [s for s in arg.lstrip("!").split("|") if s]
    for i, s in enumerate(lines):
        _kit_text(k, s.replace("_", " "), (0, 0.24, 5.0 + 1.2 * ((len(lines) - 1) / 2 - i)), 1.05, "#f4f7f2", flip, emit=0.6)


def paper(k, arg=""):
    """A sheet of paper standing upright (front +y) with big pencil letters: "paper@MIA"; ! = mirror writing."""
    k.box((2.5, 0.05, 1.9), (0, 0, 0.95), "#fbfaf4", rough=0.9, bevel=0)
    for z in (0.35, 0.65, 0.95, 1.25, 1.55):
        k.box((2.3, 0.02, 0.02), (0, 0.03, z), "#9ec3e6", bevel=0)
    if arg:
        _kit_text(k, arg.lstrip("!").replace("_", " "), (0, 0.05, 0.92), 0.95, "#26262b", arg.startswith("!"))


def pencil(k):
    k.cyl(0.09, 1.3, (0, 0, 0.75), "#f7b32b", sides=8, bevel=0)
    k.cyl(0.02, 0.22, (0, 0, 0.0), "#2b2b2b", r2=0.09, sides=8, bevel=0)
    k.cyl(0.095, 0.16, (0, 0, 1.45), "#f28b9b", sides=8, bevel=0)


# ---- the curtain kit ("Never OPEN the Curtains", 2026-12-30)
def curtain(k, arg=""):
    """One heavy curtain panel, 4.1 wide and 9 high, centred (slide it with a path). "curtain@plum", default red."""
    a, b = {"plum": ("#4b2a5e", "#5c3672"), "teal": ("#1c6670", "#237c86"), "blue": ("#2b3f78", "#35509a")}.get(arg, ("#7d1f2d", "#96293a"))
    for i in range(9):
        k.box((0.5, 0.26 + 0.14 * (i % 2), 9.0), (-1.84 + 0.46 * i, 0, 4.7), (a, b)[i % 2], rough=0.95, bevel=0.1)
    k.box((4.1, 0.46, 0.35), (0, 0, 0.42), a, rough=0.95, bevel=0.06)


def _shade_part(k, size, loc, rot=0):
    _dark(k.box(size, loc, "#000000", rot=(0, rot, 0), bevel=0), "#05070f")


def curtain_shade(k, arg=""):
    """The outline of a tall thin figure on a closed curtain (upright, faces +y, 8 high). "@up": one hand raised, "@knock"."""
    for i, (size, loc, rot) in enumerate((((0.72, 0.03, 3.6), (-0.45, 0, 1.8), 0), ((0.72, 0.03, 3.6), (0.45, 0, 1.8), 0),
                                          ((1.75, 0.03, 2.9), (0, 0, 4.9), 0), ((2.3, 0.03, 0.5), (0, 0, 6.2), 0), ((0.5, 0.03, 0.5), (0, 0, 6.6), 0),
                                          ((1.25, 0.03, 1.45), (0, 0, 7.4), 0), ((0.5, 0.03, 3.9), (-1.35, 0, 4.4), 6))):
        _shade_part(k, size, (loc[0], i * 0.003, loc[2]), rot)
    if arg:
        up = 1.0 if arg == "up" else 0.55
        _shade_part(k, (0.5, 0.03, 2.1), (1.55, 0.024, 5.6), 24)
        _shade_part(k, (0.46, 0.03, 2.2), (1.95 - 0.15 * (1 - up), 0.027, 7.1 - 0.35 * (1 - up)), -4 if arg == "up" else -26)
        x, z = (1.9, 8.25) if arg == "up" else (1.45, 7.8)
        for j in range(4):
            _shade_part(k, (0.13, 0.03, 0.85), (x - 0.27 + 0.18 * j, 0.03 + j * 0.002, z + 0.2), -12 + 8 * j)
    else:
        _shade_part(k, (0.5, 0.03, 3.9), (1.35, 0.024, 4.4), -6)


def pale_hand(k):
    """Long pale fingers curling around a curtain's edge from behind: the edge is x 0, the fingers lie over -x (front +y)."""
    skin, joint, nail = "#d5dde0", "#b9c4c9", "#4a4f5c"
    for i, (z, L) in enumerate(((0.0, 1.5), (0.42, 1.85), (0.84, 1.75), (1.26, 1.35))):
        k.box((L * 0.55, 0.26, 0.3), (0.12 - L * 0.27, 0.42, z), skin, rough=0.7, bevel=0.1)
        k.sphere(0.19, (0.12 - L * 0.55, 0.44, z), joint, rough=0.7)
        k.box((L * 0.5, 0.22, 0.25), (0.12 - L * 0.78, 0.4, z - 0.06), skin, rot=(0, -9, 0), rough=0.7, bevel=0.09)
        k.box((0.2, 0.06, 0.16), (0.12 - L * 1.02, 0.52, z - 0.1), nail, rot=(0, -9, 0), rough=0.4, bevel=0.02)
    k.box((0.5, 0.7, 1.7), (0.3, 0.1, 0.62), skin, rough=0.7, bevel=0.14)
    k.box((0.6, 2.6, 0.75), (0.42, -1.4, 0.5), skin, rough=0.7, bevel=0.16)


def snowfall(k):
    """Snowflakes, 30 x 20 studs, repeating every 12 studs: move z from 12 to 0 in a loop (front of the house: y -4..16)."""
    r = random.Random(9)
    bm = bmesh.new()
    for _ in range(210):
        x, y, z, s = r.uniform(-15, 15), r.uniform(-4, 9), r.uniform(0, 12), r.uniform(0.09, 0.2)
        for j in range(-1, 3):
            m = bmesh.ops.create_cube(bm, size=1.0)["verts"]
            bmesh.ops.scale(bm, vec=(s, s, s), verts=m)
            bmesh.ops.translate(bm, vec=(x, y, z + 12 * j), verts=m)
    k._ob(bm, "#f4f8ff", (0, 0, 0), (0, 0, 0), 0.6, 0.5, 0.0, False).visible_shadow = False


def moving_box(k):
    """A closed cardboard box with tape."""
    k.box((2.2, 1.9, 1.8), (0, 0, 0.9), "#c08c50", rough=0.9, bevel=0.05)
    k.box((2.24, 0.4, 1.84), (0, 0, 0.92), "#e2c48c", rough=0.6, bevel=0.0)
    k.box((0.9, 0.04, 0.5), (0.35, 0.96, 0.6), "#f4efe2", rough=0.8, bevel=0)


def blanket_on(k):
    """A thick blanket over somebody lying in the window_room bed (put it at [-8.6, -0.9, 2.65])."""
    k.box((5.4, 6.6, 1.3), (0, 0, 0.65), "#3f6fc0", rough=0.95, bevel=0.35)
    k.box((2.7, 6.2, 0.8), (0, -0.1, 1.15), "#4a7bd0", rough=0.95, bevel=0.32)
    k.box((5.5, 0.8, 1.45), (0, -3.0, 0.75), "#dfe8fa", rough=0.95, bevel=0.3)


def sunbeam(k):
    """Morning sun through a crack between curtains (back wall): a bright strip in the gap and one along the floor."""
    k.box((0.7, 0.05, 6.2), (0, 0, 5.4), "#fff3c4", emit=1.3, bevel=0)
    ob = k.box((0.9, 9.0, 0.03), (0, 5.2, 0.12), "#ffe08a", emit=0.7, bevel=0)
    ob.visible_shadow = False
    _light(k, (0, 3.0, 5.0), "#ffd98a", 170.0, 0.6)


def bed_clock(k, arg=""):
    """A nightstand with a red digital alarm clock: "bed_clock@11:55"."""
    k.box((2.4, 1.8, 2.6), (0, 0, 1.3), "#7a4a2a", rough=0.6)
    k.box((2.0, 0.1, 0.9), (0, 0.92, 1.8), "#8c5733", rough=0.6)
    k.sphere(0.13, (0, 1.0, 1.8), "#e0b04a", rough=0.3)
    k.box((2.1, 0.9, 1.15), (0, 0.1, 3.2), "#1b2030", rough=0.4, bevel=0.12)
    k.box((1.85, 0.05, 0.85), (0, 0.56, 3.2), "#090b12", rough=0.4, bevel=0)
    _kit_text(k, arg or "2:00", (0, 0.6, 3.2), 0.78, "#ff3b30", emit=3.0)


def road_sign(k, arg=""):
    """A green road sign on two posts: "road_sign@MOM|300_KM"."""
    for x in (-2.4, 2.4):
        k.cyl(0.16, 9.0, (x, -0.2, 4.5), "#9aa3ad", sides=10, bevel=0)
    k.box((7.0, 0.2, 3.8), (0, 0, 7.6), "#f4f7f2", rough=0.5)
    k.box((6.7, 0.1, 3.5), (0, 0.1, 7.6), "#17714a", rough=0.5, bevel=0)
    lines = [s for s in arg.split("|") if s]
    for i, s in enumerate(lines):
        _kit_text(k, s.replace("_", " "), (0, 0.18, 7.6 + 1.5 * ((len(lines) - 1) / 2 - i)), 1.35, "#ffffff", emit=0.5)


def church_tower(k):
    """A stone church tower, 34 high, with a clock at midnight and an open belfry (hang "church_bell" at z 23)."""
    st, dk = "#8d93a6", "#6a7084"
    k.box((10, 10, 21), (0, 0, 10.5), st, rough=0.9, bevel=0.1)
    k.box((11, 11, 0.8), (0, 0, 21.2), dk, rough=0.9)
    for x in (-4.2, 4.2):
        for y in (-4.2, 4.2):
            k.box((1.6, 1.6, 7), (x, y, 25), st, rough=0.9)
    k.box((11, 11, 0.8), (0, 0, 28.7), dk, rough=0.9)
    k.cyl(7.6, 7.5, (0, 0, 32.8), "#39415c", r2=0.0, sides=4, rot=(0, 0, 45), bevel=0)
    k.box((3.2, 0.3, 6), (0, 5.0, 3), "#4a2c17", rough=0.7)
    k.cyl(3.2, 0.4, (0, 5.1, 16), "#39415c", rot=(90, 0, 0), sides=32)
    k.cyl(2.8, 0.2, (0, 5.3, 16), "#ffeec2", rot=(90, 0, 0), sides=32, emit=1.1)
    for i in range(12):
        a = math.radians(i * 30)
        k.box((0.22, 0.1, 0.55), (math.sin(a) * 2.35, 5.45, 16 + math.cos(a) * 2.35), "#1f2937", rot=(0, i * 30, 0), bevel=0.0)
    k.box((0.34, 0.1, 1.5), (0.06, 5.5, 16.7), "#111111", bevel=0.0)
    k.box((0.2, 0.1, 2.2), (-0.04, 5.56, 17.0), "#111111", bevel=0.0)
    _light(k, (0, 3.4, 27.0), "#ffd28a", 2600.0, 1.0)


def church_bell(k):
    """The bell: hangs down from its origin (swing it with the pitch of a path)."""
    k.cyl(0.25, 1.0, (0, 0, -0.4), "#6b452b", sides=10)
    k.cyl(2.1, 2.6, (0, 0, -2.2), "#d9a43a", r2=1.1, sides=24, rough=0.3)
    k.cyl(2.4, 0.4, (0, 0, -3.6), "#c08a28", sides=24, rough=0.3)
    k.sphere(0.45, (0, 0, -4.0), "#5a4320")


# ---- the level kit ("The Secret LEVEL", 2026-12-30): level tags, status windows, magic, guild gear, the portal
_GLOW = {"blue": ("#5cc8ff", "#0c2a4a", "#d8f2ff"), "gold": ("#ffc93c", "#17120a", "#ffe9a8"), "red": ("#ff4438", "#2a0808", "#ffd6d0")}


def _fit(ob, w, h):
    """Shrink a text object until it fits w x h."""
    bpy.context.view_layer.update()
    d = ob.dimensions
    f = min(1.0, w / max(d.x, 1e-3), h / max(d.y, 1e-3))
    ob.scale = (ob.scale[0] * f, ob.scale[1] * f, 1)


def level_tag(k, arg=""):
    """Worn: the floating level sign above a head, always turned to the camera: "level_tag@Lv.1", "level_tag@Lv.25|gold"."""
    txt, _, col = (arg or "Lv.1").partition("|")
    glow, dark, light = _GLOW[col or "blue"]
    cam = bpy.context.scene.camera
    piv = bpy.data.objects.new("level_tag_face", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.parent = k.root
    piv.location = (0, 0, 6.95)
    if cam:
        c = piv.constraints.new("COPY_ROTATION")
        c.target = cam
    parts = [k.box((2.7, 1.12, 0.05), (0, 0, 0), glow, emit=1.6, bevel=0), k.box((2.5, 0.92, 0.05), (0, 0, 0.03), dark, emit=0.25, bevel=0)]
    t = _kit_text(k, txt.replace("_", " "), (0, 0, 0.08), 0.95, light, rot=(0, 0, 0), emit=2.2)
    _fit(t, 2.2, 0.62)
    for o in parts + [t]:
        o.parent = piv
        o.visible_shadow = False


def sys_window(k, arg=""):
    """A floating holographic status window (front +y, 6.4 x 4.2): "sys_window@gold|TITLE|LINE|LINE" (blue = everyone, gold = the
    secret system, red). See-through glass, scan lines, double glowing frame, corner brackets, little sparks."""
    import town_kit as TK
    col, *lines = (arg or "blue|STATUS").split("|")
    glow, dark, light = _GLOW[col]
    obs = [TK.quad("holo", 6.3, 4.1, TK.holo_mat("fx_holo_" + col, glow, 0.86 if col != "gold" else 0.88), k.root, (0, 0, 2.1))]
    for (w, h, t, e, c) in ((6.4, 4.2, 0.075, 3.4, glow), (6.02, 3.82, 0.03, 1.6, glow)):   # two thin frames
        for sx in (-1, 1):
            obs.append(k.box((t, 0.06, h), (sx * w / 2, 0.04, 2.1), c, emit=e, bevel=0))
            obs.append(k.box((w, 0.06, t), (0, 0.04, 2.1 + sx * h / 2), c, emit=e, bevel=0))
    for sx in (-1, 1):                                                                 # corner brackets
        for z in (0.0, 4.2):
            obs.append(k.box((1.2, 0.12, 0.15), (sx * 2.75, 0.06, z), light, emit=3.2, bevel=0))
            obs.append(k.box((0.15, 0.12, 0.95), (sx * 3.28, 0.06, z + (0.4 if z < 2 else -0.4)), light, emit=3.2, bevel=0))
        for i in range(5):                                                             # side ticks
            obs.append(k.box((0.16, 0.05, 0.06), (sx * 3.52, 0.02, 1.3 + i * 0.4), glow, emit=2.4, bevel=0))
    r = random.Random(len(arg or ""))
    for i in range(12):                                                                # pixels breaking off the edge
        s_ = r.uniform(0.05, 0.13)
        obs.append(k.box((s_, s_, s_), (r.choice((-1, 1)) * r.uniform(3.4, 4.2), r.uniform(-0.2, 0.3), r.uniform(0, 4.4)), glow, emit=3.5, bevel=0))
    head = lines[0] if lines else ""
    body = lines[1:]
    if body:
        obs.append(k.box((5.7, 0.05, 0.05), (0, 0.08, 3.08), glow, emit=3.0, bevel=0))
        obs.append(k.box((1.2, 0.06, 0.11), (0, 0.09, 3.08), light, emit=3.0, bevel=0))
    t = _kit_text(k, head.replace("_", " "), (0, 0.1, 3.55 if body else 2.1), 0.8 if body else 1.2 if len(head) > 2 else 3.4, glow, emit=2.6)
    _fit(t, 5.5, 0.6 if body else 1.3 if len(head) > 2 else 2.8)
    obs.append(t)
    n = len(body)
    for i, s in enumerate(body):
        step = min(1.0, 2.7 / n)
        t = _kit_text(k, s.replace("_", " "), (0, 0.1, 1.58 + step * ((n - 1) / 2 - i)), 1.0 if n > 1 else 2.6, light, emit=2.2)
        _fit(t, 5.3, 0.62 * step + 0.06 if n > 1 else 1.7)
        obs.append(t)
    for o in obs:
        o.visible_shadow = False
    _light(k, (0, 1.6, 2.0), glow, 70.0 if col != "gold" else 150.0, 0.8)


def fireball(k):
    """A burning ball of fire magic (hand or thrown)."""
    for (r, c, e) in ((0.62, "#ff7a1a", 3.0), (0.4, "#ffe27a", 6.0)):
        k.sphere(r, (0, 0, 0.6), c, emit=e).visible_shadow = False
    for i in range(7):
        a = i * 0.9
        k.cyl(0.24, 0.8, (0.42 * math.cos(a), 0.42 * math.sin(a), 0.95), "#ff5a14", rot=(12 * math.sin(a), 12 * math.cos(a), 0), r2=0.0, sides=6, emit=3.0, bevel=0).visible_shadow = False
    _light(k, (0, 0, 0.8), "#ff8a3a", 120.0, 0.5)


def armor(k, arg=""):
    """Worn on the torso: a shining breastplate with gold trim, shoulder plates and a cape. "armor@#7a1fa2" = cape colour."""
    st, gd = "#c9d3df", "#f2c14e"
    k.box((2.14, 1.16, 1.75), (0, 0, 0.14), st, rough=0.16, bevel=0.1)
    k.box((2.2, 1.22, 0.24), (0, 0, -0.8), gd, rough=0.25, bevel=0.05)
    k.box((0.2, 1.24, 1.5), (0, 0.0, 0.2), gd, rough=0.25, bevel=0.03)
    k.box((1.5, 0.1, 0.2), (0, 0.6, 0.62), gd, rough=0.25, bevel=0.03)
    k.sphere(0.24, (0, 0.62, 0.2), "#4cc9ff", emit=1.5)
    for sx in (-1, 1):
        k.box((1.0, 1.35, 0.4), (sx * 1.42, 0, 1.08), st, rot=(0, sx * 10, 0), rough=0.16, bevel=0.1)
        k.box((1.04, 1.4, 0.14), (sx * 1.45, 0, 0.92), gd, rot=(0, sx * 10, 0), rough=0.25, bevel=0.04)
    k.box((2.1, 0.12, 3.6), (0, -0.72, -0.8), arg or "#c0392b", rot=(-5, 0, 0), rough=0.9, bevel=0.03)


def sword(k, arg=""):
    """A knight's sword (hand); "sword@gold" glows (secret weapon)."""
    gold = arg == "gold"
    k.box((0.2, 0.75, 0.2), (0, -0.4, 0.1), "#5b3a1e", bevel=0.05)
    k.box((1.1, 0.2, 0.26), (0, 0.02, 0.1), "#f2c14e", rough=0.3, bevel=0.05)
    k.box((0.36, 2.9, 0.1), (0, 1.55, 0.1), "#ffd75a" if gold else "#dfe7ef", rough=0.15, emit=2.4 if gold else 0.0, bevel=0.03)
    k.box((0.25, 0.4, 0.09), (0, 3.05, 0.1), "#ffd75a" if gold else "#dfe7ef", rot=(0, 0, 45), rough=0.15, emit=2.4 if gold else 0.0, bevel=0.02)
    if gold:
        _light(k, (0, 1.5, 0.3), "#ffcf5a", 60.0, 0.4)


def broom(k):
    k.cyl(0.09, 4.4, (0, 0, 2.9), "#a8743f", sides=8, bevel=0)
    k.box((1.2, 0.5, 0.3), (0, 0, 0.85), "#8a5a34", bevel=0.05)
    for i in range(6):
        k.box((0.17, 0.4, 0.8), (-0.5 + 0.2 * i, 0, 0.4), "#e0b85a", rot=(0, (i - 2.5) * 4, 0), rough=0.95, bevel=0.02)


def trash_bag(k):
    k.sphere(1.0, (0, 0, 0.8), "#23262f", scale=(1.1, 1.0, 0.85), rough=0.35)
    k.cyl(0.3, 0.45, (0, 0, 1.75), "#23262f", r2=0.42, sides=9, rough=0.35)


def core_broken(k):
    """A magic core, cracked in two and gone dark (floats)."""
    for sx in (-1, 1):
        k.cyl(1.1, 1.5, (sx * 0.42, 0, 2.6), "#3d6f94", rot=(0, sx * 9, 0), r2=0.0, sides=6, rough=0.2, emit=0.12, bevel=0)
        k.cyl(1.1, 1.5, (sx * 0.42, 0, 1.1), "#325c7c", rot=(180, -sx * 9, 0), r2=0.0, sides=6, rough=0.2, emit=0.12, bevel=0)
    for (x, z, r, L) in ((0.0, 2.9, 14, 0.9), (0.08, 2.2, -22, 0.8), (-0.06, 1.5, 18, 0.9), (0.05, 0.9, -14, 0.7)):
        k.box((0.12, 2.0, L), (x, 0.0, z), "#0b0d14", rot=(0, r, 0), bevel=0)
        k.box((0.06, 2.1, L), (x, 0.02, z), "#ff5a48", rot=(0, r, 0), emit=2.4, bevel=0)
    for (x, z, a) in ((-1.7, 1.0, 20), (1.75, 1.4, 50), (1.5, 3.2, 10), (-1.5, 3.0, 70)):
        k.box((0.3, 0.3, 0.4), (x, 0.1, z), "#3d6f94", rot=(a, a, 0), rough=0.2, emit=0.15)


def tv_big(k, arg=""):
    """A big flat TV on a low board; the screen is a hole (x -3.6..3.6, z 1.3..6.7): real characters stand 1.6 studs behind it."""
    for x in (-3.85, 3.85):
        k.box((0.5, 0.5, 6.0), (x, 0, 4.0), "#14161d", rough=0.3, bevel=0.06)
    for z in (1.15, 6.85):
        k.box((8.2, 0.5, 0.5), (0, 0, z), "#14161d", rough=0.3, bevel=0.06)
    k.box((9.4, 2.0, 0.9), (0, 0.1, 0.45), "#7a4a2a", rough=0.6)
    k.box((10.6, 0.1, 9.0), (0, -4.2, 4.5), "#2f6fd6", emit=0.55, bevel=0)
    for x in (-5.0, 5.0):
        k.box((0.1, 4.2, 9.0), (x, -2.1, 4.5), "#1d3f88", emit=0.3, bevel=0)
    for i in range(9):
        k.box((0.35, 0.05, 11), (0, -4.1 + i * 0.004, 3.6), "#5f9cf5", rot=(0, i * 20, 0), emit=0.7, bevel=0)
    k.box((7.2, 0.08, 1.0), (0, 0.05, 1.95), "#c81e2b", emit=0.7, bevel=0)
    t = _kit_text(k, (arg or "HEROES LIVE").replace("_", " "), (0, 0.12, 1.95), 0.8, "#ffffff", emit=1.4)
    _fit(t, 6.4, 0.6)
    _light(k, (0, -0.9, 6.2), "#dbe8ff", 160.0, 0.8)


def guild_gate(k, arg=""):
    """A guild's gate across a street: two stone pillars, banners and a golden sign ("guild_gate@DRAGON_GUILD")."""
    for sx in (-1, 1):
        k.box((2.0, 2.0, 11), (sx * 8.4, 0, 5.5), "#8d93a6", rough=0.9, bevel=0.12)
        k.box((2.6, 2.6, 0.8), (sx * 8.4, 0, 11.2), "#6a7084", rough=0.9, bevel=0.1)
        k.box((1.7, 0.12, 5.4), (sx * 8.4, 1.1, 7.2), "#7a1fa2", rough=0.9, bevel=0)
        k.box((0.9, 0.14, 0.9), (sx * 8.4, 1.14, 8.2), "#f2c14e", rot=(0, 45, 0), rough=0.4, bevel=0)
    k.box((14.8, 1.0, 2.6), (0, 0, 11.4), "#4a2c17", rough=0.7, bevel=0.1)
    k.box((14.0, 0.1, 2.0), (0, 0.52, 11.4), "#2a1a10", rough=0.8, bevel=0)
    t = _kit_text(k, (arg or "HERO GUILD").replace("_", " "), (0, 0.62, 11.4), 1.6, "#ffcf4a", emit=0.9)
    _fit(t, 13.0, 1.35)


def skyline(k, arg=""):
    """Skyscrapers in the distance, 150 wide and up to 62 high, windows lit ("skyline@red" for the red sky)."""
    r = random.Random(4)
    body = ("#3a1620", "#4a1c28", "#331019") if arg == "red" else ("#5f7ba6", "#7189b3", "#506a96")
    lit = "#ff9a6a" if arg == "red" else "#cfe6ff"
    bm = bmesh.new()
    for i in range(17):
        x, y, w, h = -76 + i * 9.5 + r.uniform(-1.5, 1.5), r.uniform(-9, 6), r.uniform(7, 10), r.uniform(26, 60)
        k.box((w, w, h), (x, y, h / 2), body[i % 3], rough=0.6, bevel=0)
        if i % 3 == 0:
            k.cyl(0.25, 9, (x, y, h + 4), body[2], sides=6, bevel=0)
        for z in range(6, int(h) - 2, 4):
            for j in range(3):
                if r.random() < 0.75:
                    m = bmesh.ops.create_cube(bm, size=1.0)["verts"]
                    bmesh.ops.scale(bm, vec=(w * 0.2, 0.1, 1.9), verts=m)
                    bmesh.ops.translate(bm, vec=(x + (j - 1) * w * 0.3, y + w / 2 + 0.06, z), verts=m)
    k._ob(bm, lit, (0, 0, 0), (0, 0, 0), 0.4, 0.8, 0.0, False)


def level_steps(k):
    """Four winner steps, each labelled with a level: people stand on top at z 1, 2.6, 4.2, 5.8 (x 5.4, 1.8, -1.8, -5.4; low = left)."""
    for i, (nm, c) in enumerate((("Lv.1", "#6b7280"), ("Lv.10", "#3b82c4"), ("Lv.50", "#7a4fd0"), ("Lv.100", "#f2b632"))):
        h, x = 1.0 + 1.6 * i, 5.4 - 3.6 * i
        k.box((3.55, 3.4, h), (x, 0, h / 2), c, rough=0.5, bevel=0.08)
        t = _kit_text(k, nm, (x, 1.74, h - 0.5), 0.8, "#ffffff", emit=0.8)
        _fit(t, 2.9, 0.55)


def aura(k):
    """Worn on the root: golden energy rising around somebody (animated flames of light, ground ring, sparks, light)."""
    import town_kit as TK
    TK.tube("aura1", 1.75, 2.5, 7.4, TK.aura_mat(), k.root)
    TK.tube("aura2", 2.2, 1.7, 5.2, TK.aura_mat("fx_aura2", "#ffb300", "#fff0c0", 1.6), k.root)
    k.torus(2.05, 0.07, (0, 0, 0.1), "#ffe08a", emit=6.0).visible_shadow = False
    k.torus(2.55, 0.03, (0, 0, 0.1), "#ffb52e", emit=5.0).visible_shadow = False
    r = random.Random(2)
    for i in range(34):
        a, R, L_ = r.uniform(0, 6.28), r.uniform(1.6, 2.9), r.uniform(0.15, 0.7)
        o = k.box((0.06, 0.06, L_), (R * math.cos(a), R * math.sin(a), 0), "#fff0b0", emit=7.0, bevel=0)
        o.visible_shadow = False
        o.driver_add("location", 2).driver.expression = "fmod(frame*%f+%f, 7.2)" % (r.uniform(0.09, 0.2), r.uniform(0, 7))
    _light(k, (0, 1.9, 3.0), "#ffc24a", 210.0, 0.8)


def bruise(k):
    """Worn on an arm: two purple bruises and a plaster (front and outside)."""
    for (x, y, z, r) in ((0.1, 0.52, 0.1, 0.24), (-0.2, 0.52, -0.55, 0.17)):
        k.sphere(r, (x, y, z), "#7a4a9a", scale=(1.25, 0.12, 1), rough=0.8)
        k.sphere(r * 0.55, (x, y + 0.02, z), "#4f2d6e", scale=(1.25, 0.12, 1), rough=0.8)
    k.box((0.62, 0.04, 0.2), (0.05, 0.53, 0.5), "#f0d0a4", rot=(0, 28, 0), bevel=0.02)


def shockwave(k):
    """Rings of pressed air with streaks (faces +y, radius 1): grow it with the scale value of a path."""
    for (R, r, c, e) in ((1.0, 0.035, "#ffffff", 5.0), (0.9, 0.012, "#ffd27a", 5.0), (0.7, 0.016, "#ffe9b8", 3.0), (0.5, 0.008, "#ffffff", 2.0)):
        k.torus(R, r, (0, 0, 0), c, rot=(90, 0, 0), seg=56, ring=6, emit=e).visible_shadow = False
    rn = random.Random(3)
    for i in range(26):
        a, R, L_ = rn.uniform(0, 6.28), rn.uniform(0.62, 1.12), rn.uniform(0.08, 0.3)
        k.box((L_, 0.01, rn.uniform(0.006, 0.02)), (R * math.cos(a), 0.02, R * math.sin(a)), "#ffffff" if i % 2 else "#ffd27a", rot=(0, -math.degrees(a), 0), emit=5.0, bevel=0).visible_shadow = False


def portal(k):
    """The S-rank portal in the sky (faces +y, radius 10): a spinning burning spiral with a rim of fire. Grow it with a path scale."""
    import town_kit as TK
    TK.quad("swirl", 20.4, 20.4, TK.swirl_mat(), k.root)
    TK.quad("swirl_halo", 40, 40, TK.halo_mat("fx_halo_red", "#ff2a14", 0.55), k.root, (0, -0.5, 0))
    k.torus(10.0, 0.4, (0, 0, 0), "#ff4a22", rot=(90, 0, 0), seg=64, emit=7.0)
    k.torus(10.7, 0.12, (0, 0.1, 0), "#ffc27a", rot=(90, 0, 0), seg=64, emit=7.0)
    r = random.Random(5)
    for i in range(40):
        a, R = r.uniform(0, 6.28), r.uniform(10.8, 15.5)
        k.box((0.14, 0.1, r.uniform(0.8, 3.6)), (R * math.cos(a), 0, R * math.sin(a)), "#ff8a4a" if i % 2 else "#ffd9a0", rot=(0, -math.degrees(a) + r.uniform(-14, 14), 0), emit=6.0, bevel=0)
    _light(k, (0, 7, 0), "#ff3a2a", 9000.0, 4.0)


# ---- the boss fight + vault kit ("The Secret LEVEL", part 2)
def _glass(k, r, h, loc, color="#bfe9ff", alpha=0.13):
    ob = k.cyl(r, h, loc, color, sides=20, rough=0.05, bevel=0)
    key = ("glass", color, alpha)
    if key not in _MATS:
        m = bpy.data.materials.new("prop_glass")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        c = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = 0.05
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        else:
            m.blend_method = "BLEND"
        _MATS[key] = m
    ob.data.materials.clear()
    ob.data.materials.append(_MATS[key])
    ob.visible_shadow = False
    return ob


def _crystal(k, z, s, color, emit=2.6):
    """A whole magic core: two six-sided cones, glowing. z = middle, s = half height."""
    for (d, r) in ((1, 0), (-1, 180)):
        k.cyl(0.62 * s, s, (0, 0, z + d * s / 2), color, rot=(r, 0, 0), r2=0.0, sides=6, rough=0.2, emit=emit, bevel=0).visible_shadow = False
    k.torus(0.72 * s, 0.05 * s, (0, 0, z), "#ffffff", emit=2.0).visible_shadow = False


_CORE = {"": "#38c6ff", "blue": "#38c6ff", "gold": "#ffbe2e", "violet": "#a66bff", "green": "#4fe08a"}


def core_glow(k, arg=""):
    """A whole, glowing magic core (floats): "core_glow@gold"."""
    c = _CORE.get(arg, arg or "#38c6ff")
    _crystal(k, 1.5, 1.4, c)
    _light(k, (0, 1.3, 1.5), c, 60.0, 0.5)


def core_drink(k, arg=""):
    """A core with a striped straw in it (hand): somebody drinks its light."""
    _crystal(k, 0.75, 0.75, "#38c6ff", 3.2)
    for i in range(6):
        k.cyl(0.07, 0.2, (0.16 + 0.03 * i, -0.1 - 0.05 * i, 1.0 + i * 0.19), "#ff3a4a" if i % 2 else "#ffffff", rot=(14, 9, 0), sides=8, bevel=0, emit=0.3)
    _light(k, (0, 0.6, 0.9), "#38c6ff", 25.0, 0.3)


def core_jar(k, arg=""):
    """A core locked in a glass jar with a name plate: "core_jar@LEO|LEVEL_1|gold"."""
    a = (arg or "").split("|")
    col = _CORE.get(a[2] if len(a) > 2 else "", "#38c6ff")
    k.cyl(1.5, 0.5, (0, 0, 0.25), "#2a3142", sides=20, rough=0.3)
    k.cyl(1.36, 0.08, (0, 0, 0.53), col, sides=20, emit=2.0, bevel=0)
    k.cyl(1.5, 0.45, (0, 0, 4.5), "#2a3142", sides=20, rough=0.3)
    k.cyl(0.5, 0.3, (0, 0, 4.85), "#8893a8", sides=12, rough=0.3)
    for sx in (-1, 1):
        k.box((0.14, 0.14, 3.8), (sx * 1.4, 0, 2.4), "#8893a8", rough=0.3, bevel=0.03)
    _crystal(k, 2.75, 1.15, col)
    _glass(k, 1.34, 3.7, (0, 0, 2.4))
    k.box((0.1, 0.03, 2.6), (-0.85, 1.06, 2.7), "#ffffff", emit=0.7, bevel=0).visible_shadow = False
    if a and a[0]:
        two = len(a) > 1 and a[1]
        k.box((3.3, 0.14, 1.5 if two else 1.0), (0, 1.56, 0.75 if two else 0.5), "#f2c14e", rough=0.3, bevel=0.04)
        k.box((3.1, 0.14, 1.3 if two else 0.8), (0, 1.6, 0.75 if two else 0.5), "#171b26", rough=0.5, bevel=0.02)
        t = _kit_text(k, a[0].replace("_", " "), (0, 1.7, 1.06 if two else 0.5), 0.7, "#ffffff", emit=1.4)
        _fit(t, 2.8, 0.5)
        if two:
            t = _kit_text(k, a[1].replace("_", " "), (0, 1.7, 0.42), 0.5, col, emit=1.6)
            _fit(t, 2.8, 0.36)
    _light(k, (0, 2.0, 2.8), col, 35.0, 0.5)


def giant_claw(k):
    """The boss's huge hand from above: arm, palm and four talons pointing down (tips at z 0)."""
    blk, dk, lava, bone = "#1f1a26", "#35293c", "#ff4a1a", "#e8dcc0"
    k.box((4.6, 4.0, 16), (0, -0.6, 15.6), blk, rough=0.6, bevel=0.4)
    k.box((0.4, 0.3, 9), (0.4, 1.5, 14), lava, rot=(0, 7, 0), emit=5.0, bevel=0)
    k.box((7.4, 4.2, 4.4), (0, 0, 6.2), dk, rough=0.6, bevel=0.5)
    k.sphere(0.95, (0, 2.0, 6.4), lava, scale=(1, 0.4, 1), emit=6.0)
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
        a = (x / 3.0) * 12
        k.box((1.45, 1.6, 2.7), (x * 1.08, 0.5, 3.6), blk, rot=(0, -a, 0), rough=0.6, bevel=0.2)
        k.box((0.16, 0.2, 1.5), (x * 1.08, 1.32, 3.6), lava, rot=(0, -a, 0), emit=5.0, bevel=0)
        k.cyl(0.62, 2.9, (x * 1.2, 0.7, 1.45), bone, rot=(180, a, 0), r2=0.0, sides=7, rough=0.6, bevel=0)


def boss_tail(k):
    """The boss's armoured tail lying along x: tip (spiked) at x 0, 16 long towards +x."""
    blk, dk, lava, bone = "#1f1a26", "#35293c", "#ff4a1a", "#e8dcc0"
    for i in range(9):
        x, s = 1.0 + i * 1.75, 0.85 + i * 0.2
        k.box((1.95, s * 1.5, s * 1.5), (x, 0, 1.6), blk if i % 2 else dk, rot=(45 if i % 2 else 0, 0, 0), rough=0.6, bevel=0.15)
        k.box((0.9, 0.2, 0.16), (x, s * 0.8, 1.6), lava, rot=(0, 20, 0), emit=5.0, bevel=0)
        k.cyl(0.3 + 0.03 * i, 1.0, (x, 0, 1.6 + s * 0.95), bone, r2=0.0, sides=6, bevel=0)
    k.sphere(1.05, (0.1, 0, 1.6), dk, rough=0.5)
    for (y, z) in ((0, 1.1), (0, -1.1), (1.0, 0.2), (-1.0, 0.2)):
        k.cyl(0.32, 1.3, (0.1, y, 1.6 + z), bone, rot=(-90 * y if y else (0 if z > 0 else 180), 0, 0), r2=0.0, sides=6, bevel=0)


def _smoke(k, m, n, w, d, h, s0, s1, seed=8):
    """n soft smoke puffs (camera-facing) in a w x d x h heap."""
    import town_kit as TK
    r = random.Random(seed)
    for i in range(n):
        z = r.uniform(0.3, h) * r.uniform(0.6, 1)
        s = r.uniform(s0, s1)
        TK.quad("puff", s, s, m, k.root, (r.uniform(-w / 2, w / 2) * (1.1 - z / h * 0.4), r.uniform(-d / 2, d / 2), z), billboard=True)


def dust_cloud(k):
    """A thick, soft cloud of dust (15 x 6 x 7.5)."""
    import town_kit as TK
    _smoke(k, TK.smoke_mat(), 34, 14, 5, 7.0, 4.5, 8.0)


def dark_smoke(k):
    """A column of dark smoke (5 x 4 x 14) for wrecks and burnt ground."""
    import town_kit as TK
    m = TK.smoke_mat("fx_smoke_dark", "#120d10", "#5a4a4e", 0.7, 0.6)
    r = random.Random(4)
    for i in range(16):
        z = 0.5 + i * 0.85
        TK.quad("puff", 2.4 + z * 0.28, 2.4 + z * 0.28, m, k.root, (r.uniform(-0.8, 0.8) + z * 0.12, r.uniform(-0.6, 0.6), z), billboard=True)


def embers(k):
    """Glowing embers drifting up through the whole street (26 x 26 x 16), always moving."""
    r = random.Random(6)
    for i in range(110):
        s = r.uniform(0.04, 0.12)
        o = k.box((s, s, s), (0, 0, 0), ("#ff7a2a", "#ffb14a", "#ff4a1a")[i % 3], rot=(45, r.uniform(0, 90), 0), emit=7.0, bevel=0)
        o.visible_shadow = False
        x, y, p = r.uniform(-13, 13), r.uniform(-18, 8), r.uniform(0, 16)
        o.location = (x, y, 0)
        o.driver_add("location", 2).driver.expression = "fmod(frame*%f+%f, 16)" % (r.uniform(0.03, 0.09), p)
        o.driver_add("location", 0).driver.expression = "%f+0.8*sin(frame*%f+%f)" % (x, r.uniform(0.03, 0.08), p)


def fireflies(k):
    """Soft floating dust in the light (day / vault): "embers" in pale gold, slower."""
    r = random.Random(7)
    for i in range(70):
        s = r.uniform(0.03, 0.07)
        o = k.sphere(s, (0, 0, 0), "#fff2c4" if i % 2 else "#bfe9ff", emit=3.0)
        o.visible_shadow = False
        x, z, p = r.uniform(-10, 10), r.uniform(0.6, 10), r.uniform(0, 6.28)
        o.location = (x, r.uniform(-9, 6), z)
        o.driver_add("location", 2).driver.expression = "%f+0.9*sin(frame*%f+%f)" % (z, r.uniform(0.02, 0.05), p)
        o.driver_add("location", 0).driver.expression = "%f+0.7*cos(frame*%f+%f)" % (x, r.uniform(0.015, 0.04), p)


def fire_wall(k):
    """A roaring wall of fire (16 x 3 x 9): three layers of animated flames, smoke on top, sparks, light."""
    import town_kit as TK
    for i, (y, h, sx) in enumerate(((-1.2, 10.5, 6.0), (0.0, 8.6, 5.0), (1.1, 6.2, 7.0))):
        TK.quad("flames%d" % i, 17, h, TK.flame_mat("fx_flame%d" % i, sx=sx, sy=1.7 + 0.3 * i, speed=0.07 + 0.012 * i), k.root, (0.6 * i - 0.6, y, h / 2 - 0.3))
    r = random.Random(3)
    for i in range(40):
        s = r.uniform(0.06, 0.16)
        x = r.uniform(-7.5, 7.5)
        o = k.box((s, s, s), (x, r.uniform(-0.5, 2.2), 0), "#ffd27a", rot=(45, 45, 0), emit=8.0, bevel=0)
        o.visible_shadow = False
        o.driver_add("location", 2).driver.expression = "fmod(frame*%f+%f, 12)" % (r.uniform(0.14, 0.32), r.uniform(0, 12))
    _light(k, (0, 3.5, 3.5), "#ff8a3a", 1000.0, 1.5)


def _tower(k, broken):
    wall, trim, lit = "#b9805f", "#8a5a44", "#ffe2a0"
    r = random.Random(3)
    H = 9 if broken else 18
    k.box((8, 6, H), (0, 0, H / 2), wall, rough=0.9, bevel=0.1)
    for z in range(2, H - 1, 3):
        for x in (-2.5, 0, 2.5):
            k.box((1.5, 0.12, 1.8), (x, 3.03, z + 0.6), "#2a2f3c" if broken or (x + z) % 2 else lit, emit=0.0 if broken else 0.5, bevel=0)
    if not broken:
        k.box((8.6, 6.6, 0.6), (0, 0, H + 0.2), trim, bevel=0.08)
        return
    for i in range(16):
        x = -3.7 + (i % 8) * 1.05
        k.box((1.1, 2.6, r.uniform(0.6, 3.6)), (x, -1.6 + 3.1 * (i // 8), H + 0.4), wall if i % 3 else trim, rot=(0, r.uniform(-12, 12), 0), rough=0.9, bevel=0.05)
    for i in range(16):
        s = r.uniform(0.6, 1.6)
        k.box((s, s, s * 0.8), (r.uniform(-5, 5), r.uniform(3.2, 5.5), s * 0.35), wall if i % 2 else trim, rot=(r.uniform(-25, 25), 20, r.uniform(0, 90)), rough=0.9, bevel=0.05)


def tower_block(k):
    """An apartment house (8 x 6 x 18); swap it for "tower_broken" when something flies through."""
    _tower(k, False)


def tower_broken(k):
    _tower(k, True)


def rubble(k):
    r = random.Random(12)
    for i in range(22):
        a, R, s = r.uniform(0, 6.28), r.uniform(0, 2.1), r.uniform(0.4, 1.1)
        k.box((s, s * r.uniform(0.6, 1), s * 0.7), (R * math.cos(a), R * math.sin(a) * 0.7, s * 0.3 + (2.1 - R) * 0.45), ("#b9805f", "#8a5a44", "#6b7280", "#9ca3af")[i % 4],
              rot=(r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 90)), rough=0.95, bevel=0.05)


def car(k):
    """A parked red car, side view along x (9.6 long); its side faces +y."""
    red, gl, dk = "#d8262f", "#8fc7e8", "#15171d"
    k.box((9.6, 4.2, 1.5), (0, 0, 1.55), red, rough=0.25, bevel=0.25)
    k.box((5.2, 3.7, 1.5), (-0.3, 0, 2.95), red, rough=0.25, bevel=0.3)
    for sy in (-1, 1):
        for x in (-1.6, 0.95):
            k.box((2.1, 0.1, 0.95), (x, sy * 1.86, 2.95), gl, rough=0.1, emit=0.15, bevel=0.03)
        for x in (-3.0, 3.0):
            k.cyl(0.95, 0.6, (x, sy * 1.95, 0.95), dk, rot=(90, 0, 0), sides=20, rough=0.8)
            k.cyl(0.45, 0.66, (x, sy * 1.95, 0.95), "#c9ced8", rot=(90, 0, 0), sides=14, rough=0.3)
        k.box((0.12, 0.7, 0.4), (4.82, sy * 1.4, 1.75), "#fff3c4", emit=1.5, bevel=0)
        k.box((0.12, 0.7, 0.4), (-4.82, sy * 1.4, 1.75), "#ff3a3a", emit=1.0, bevel=0)
    k.box((9.9, 4.3, 0.35), (0, 0, 0.95), dk, rough=0.5, bevel=0.08)


def spark_burst(k):
    """A ball of glowing sparks (radius 1): grow it with a path scale."""
    r = random.Random(9)
    for i in range(170):
        z = r.uniform(-1, 1)
        a, R = r.uniform(0, 6.28), r.uniform(0.35, 1.0)
        q = math.sqrt(1 - z * z) * R
        s = r.uniform(0.012, 0.04)
        k.box((s, s, s), (q * math.cos(a), q * math.sin(a), z * R), ("#ffd75a", "#ff8a1c", "#fff3c4", "#ff4a1a")[i % 4], rot=(45, 45, 0), emit=6.0, bevel=0).visible_shadow = False


def soot(k):
    """Worn on torso, arms and legs: black soot smears (ruined clothes)."""
    m = bpy.data.materials.get("soot_mat")
    if not m:
        m = bpy.data.materials.new("soot_mat")
        m.use_nodes = True
        nt = m.node_tree
        N, L = nt.nodes.new, nt.links.new
        b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.012, 0.009, 0.007, 1)
        b.inputs["Roughness"].default_value = 1.0
        tc, n, r = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 1.7, 6.0, 0.68
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Max"].default_value = 0.47, 0.60, 0.92
        L(tc.outputs["Object"], n.inputs["Vector"])
        L(n.outputs["Fac"], r.inputs["Value"])
        L(r.outputs["Result"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            m.blend_method = "BLEND"
    o = k.box((1.05, 1.07, 1.96), (0, 0, 0), "#17130f", rough=1.0, bevel=0)
    o.data.materials.clear()
    o.data.materials.append(m)
    o.visible_shadow = False


def gold_arrow(k):
    """A glowing arrow on the ground, pointing to +y (4 long)."""
    for dz, c, e, s in ((0.06, "#5a3b00", 0.6, 1.16), (0.12, "#ffcf4a", 4.5, 1.0)):
        k.box((0.9 * s, 2.4 * s, 0.05), (0, -0.7, dz), c, emit=e, bevel=0)
        k.cyl(1.35 * s, 0.05, (0, 1.1, dz), c, rot=(0, 0, 90), sides=3, emit=e, bevel=0)
    _light(k, (0, 0, 1.4), "#ffcf4a", 60.0, 0.6)


def town_hall(k):
    """The town hall front: columns, a clock, a golden sign (30 x 8 x 22)."""
    w, tr, dk = "#e8dfcc", "#c9b991", "#2b3142"
    k.box((28, 7, 13), (0, -2, 6.5), w, rough=0.85, bevel=0.1)
    k.box((30, 9, 1.2), (0, -1.6, 13.4), tr, rough=0.8, bevel=0.1)
    k.box((9, 6, 7), (0, -2, 17), w, rough=0.85, bevel=0.1)
    k.cyl(6.6, 4.0, (0, -2, 22.4), "#2f6f9f", rot=(0, 0, 45), r2=0.0, sides=4, bevel=0)
    k.cyl(2.2, 0.3, (0, 1.1, 17.4), "#ffffff", rot=(90, 0, 0), sides=28, emit=0.9, bevel=0)
    k.box((0.24, 0.1, 1.6), (0, 1.32, 18.0), dk, bevel=0)
    k.box((1.2, 0.1, 0.24), (0.5, 1.32, 17.4), dk, bevel=0)
    for x in (-12, -7.2, 7.2, 12, -3.6, 3.6):
        k.cyl(0.85, 11.4, (x, 2.3, 6.4), "#f6f0e2", sides=16, rough=0.7)
        k.box((2.1, 2.1, 0.6), (x, 2.3, 0.5), tr, bevel=0.06)
    k.box((4.4, 0.3, 8), (0, 1.6, 4), "#5a3820", rough=0.6, bevel=0.05)
    for x in (-9.6, 9.6):
        k.box((2.6, 0.2, 5), (x, 1.6, 6), "#ffd98a", emit=0.9, bevel=0)
    k.box((14, 0.4, 2.2), (0, 3.2, 12.0), dk, bevel=0.06)
    t = _kit_text(k, "TOWN HALL", (0, 3.45, 12.0), 1.8, "#ffcf4a", emit=1.6)
    _fit(t, 12.4, 1.4)
    k.box((30, 5, 0.4), (0, 3, 0.2), tr, bevel=0.05)


def secret_stairs(k):
    """An open trapdoor with golden light and stairs going down (7 x 5; walk in from +x, sinking)."""
    k.box((7.4, 0.5, 0.7), (0, -2.6, 0.35), "#6b7280", rough=0.9, bevel=0.08)
    k.box((7.4, 0.35, 0.3), (0, 2.6, 0.15), "#6b7280", rough=0.9, bevel=0.05)
    k.box((0.5, 5.4, 0.7), (-3.6, 0, 0.35), "#6b7280", rough=0.9, bevel=0.08)
    k.box((6.8, 0.35, 4.8), (0, -3.6, 2.5), "#7a5230", rot=(-14, 0, 0), rough=0.8, bevel=0.06)
    for x in (-2.2, 0, 2.2):
        k.box((0.3, 0.12, 4.8), (x, -3.35, 2.55), "#4b5563", rot=(-14, 0, 0), bevel=0)
    for i in range(7):                                                      # steps get darker towards -x
        c = ("#ffe9a8", "#ffd566", "#eab038", "#b9812a", "#7c541c", "#472f12", "#1c1208")[i]
        k.box((0.98, 4.9, 0.03), (3.0 - i * 1.0, 0, 0.04), c, emit=1.6 - i * 0.2, bevel=0)
        k.box((0.1, 4.9, 0.035), (3.5 - i * 1.0, 0, 0.045), "#20160a", bevel=0)
    _light(k, (0, 1.0, 2.0), "#ffcf4a", 220.0, 1.0)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon fire_pit flames flames_low smoke_puff night_light_moon pine_wall "
    "bush firewood tent rain egg egg_cracked egg_shells potato rock pancakes pet_fence show_stage lightning flash family_photo family_photo_extra wall_clock cold_light "
    "ground_shadow ground_shadow_leo wall_shadow wall_shadow_eyes flashlight flashlight_off backpack_light backpack_light_off backpack lead_shoe lead_shoes "
    "street_lamp street_lamp_off doorway counter sleeve_glow milk_glass veggies siren_pole siren_pole_on "
    "mirror_big mirror_covered blanket_floor board paper pencil "
    "curtain curtain_shade pale_hand snowfall moving_box blanket_on sunbeam bed_clock road_sign church_tower church_bell "
    "level_tag sys_window fireball armor sword broom trash_bag core_broken tv_big guild_gate skyline level_steps aura bruise shockwave portal "
    "core_glow core_drink core_jar giant_claw boss_tail dust_cloud fire_wall tower_block tower_broken rubble car spark_burst soot dark_smoke embers fireflies gold_arrow town_hall secret_stairs").split()}


def build(name, parent=None):
    name, _, arg = name.partition("@")
    k = Kit("prop_" + name)
    BUILDERS[name](k, arg) if arg and name in ("counter", "board", "paper", "mirror_big", "curtain", "curtain_shade", "bed_clock", "road_sign",
                                                    "level_tag", "sys_window", "armor", "sword", "tv_big", "guild_gate", "skyline", "core_glow", "core_jar") else BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
