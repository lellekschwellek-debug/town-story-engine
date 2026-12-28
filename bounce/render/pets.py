"""Pets for the adoption story ("Potato", 2026-12-28): chunky toy-like animals, all facing +y at yaw 0, base at z = 0.

  pup[:sad|:lie][:glow]     a round brown puppy that looks like a potato (2.9 tall); glow = lit up gold with a real light
  cat[:#colour]             tall ears, long tail (2.8)
  unicorn[:#mane colour]    white, gold horn, long mane (5.4)
  dragon[:#colour]          horns, belly plates, flapping wings (4.8)
  snail                     pink spiral shell, eyes on stalks (2.0)
Legs are pivots named "deerleg_*" (sets.prop swings them while the path moves; "stride" = studs per step), tails are
"pettail" pivots (sets.prop wags them; "wag" = degrees)."""
import math

import bpy


def _pivot(k, name, loc, rot=(0, 0, 0), **props):
    p = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(p)
    p.parent, p.location, p.rotation_euler = k.root, loc, tuple(math.radians(a) for a in rot)
    for a, v in props.items():
        p[a] = v
    return p


def _under(p, *parts):
    for o in parts:
        o.parent = p


def _eyes(k, x0, y, z, r, lid=None, sad=False, glow=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.12), rough=0.3, emit=0.6 if glow else 0.0)
        k.sphere(r * 0.68, (sx * x0 * 0.95, y + r * 0.3, z - r * 0.08), "#1b1210", scale=(1, 0.5, 1.05), rough=0.15)
        k.sphere(r * 0.22, (sx * x0 * 0.95 + r * 0.2, y + r * 0.62, z + r * 0.25), "#ffffff", rough=0.2, emit=0.8)
        if sad:
            k.box((r * 2.2, r * 0.9, r * 0.75), (sx * x0, y + r * 0.2, z + r * 0.85), lid, rot=(0, sx * 20, 0), bevel=0.05)


def _legs(k, xs, ys, h, w, color, paw, stride=2.0, emit=0.0):
    for i, (sx, y) in enumerate(((-1, ys[0]), (1, ys[0]), (1, ys[1]), (-1, ys[1]))):
        p = _pivot(k, "deerleg_%d" % i, (sx * xs, y, h), side=1 if i % 2 else -1, stride=stride)
        _under(p, k.box((w, w, h * 0.95), (0, 0, -h * 0.45), color, bevel=0.1, emit=emit),
               k.box((w * 1.15, w * 1.35, h * 0.28), (0, w * 0.12, -h * 0.86), paw, bevel=0.08, emit=emit))


def pup(k, pose="", glow=False):
    e = 0.42 if glow else 0.0
    coat, dark, pale = ("#ffb52e", "#f59a14", "#ffe7a0") if glow else ("#cc955c", "#a06d40", "#f0d3a6")
    lie, sad = pose == "lie", pose in ("sad", "lie")
    dz = -0.5 if lie else 0.0
    k.sphere(1.05, (0, -0.25, 1.35 + dz), coat, scale=(0.98, 1.28, 0.86), rough=0.75, emit=e)       # potato body
    for (x, y, z, r) in ((0.72, -0.5, 1.85, 0.2), (-0.8, -0.1, 1.6, 0.16), (-0.35, -1.0, 2.0, 0.18), (0.85, 0.3, 1.2, 0.13)):
        k.sphere(r, (x, y, z + dz), dark, scale=(1, 1, 0.6), rough=0.8, emit=e)                    # potato spots
    hz = 2.0 + dz - (0.35 if sad else 0.0)
    k.sphere(0.88, (0, 0.95, hz), coat, scale=(1.05, 0.9, 0.92), rough=0.75, emit=e)                # head
    k.sphere(0.42, (0, 1.66, hz - 0.26), pale, scale=(1.1, 0.8, 0.75), rough=0.7, emit=e)           # snout
    k.sphere(0.15, (0, 1.98, hz - 0.12), "#1b1210", scale=(1.3, 0.8, 0.9), rough=0.2)
    if sad:
        k.box((0.3, 0.06, 0.07), (0, 1.98, hz - 0.46), "#4a2a1a", bevel=0.02)
    else:
        k.box((0.26, 0.12, 0.3), (0, 1.88, hz - 0.56), "#f472b6", bevel=0.08)                       # tongue
    _eyes(k, 0.4, 1.58, hz + 0.2, 0.27, lid=coat, sad=sad, glow=glow)
    for sx in (-1, 1):                                                                              # floppy ears
        k.box((0.3, 0.5, 0.85), (sx * (0.95 if not sad else 0.92), 0.75, hz + (0.1 if not sad else -0.12)), dark,
              rot=(0, sx * (-28 if not sad else -6), 0), bevel=0.12, emit=e)
    if lie:
        for sx in (-1, 1):
            k.box((0.4, 1.0, 0.34), (sx * 0.55, 1.35, 0.18), pale, bevel=0.12, emit=e)
            k.box((0.4, 0.9, 0.34), (sx * 0.85, -1.0, 0.18), pale, bevel=0.12, emit=e)
    else:
        _legs(k, 0.55, (0.55, -0.95), 0.85, 0.42, coat, pale, emit=e)
    t = _pivot(k, "pettail", (0, -1.45, 1.6 + dz), (-35 if not sad else -120, 0, 0), wag=0.0 if sad else 32.0)
    _under(t, k.box((0.3, 0.3, 1.35), (0, 0, 0.62), dark, bevel=0.12, emit=e))
    k.torus(0.72, 0.09, (0, 0.5, 1.75 + dz), "#3b82f6", rot=(68, 0, 0))                             # blue collar
    if glow:
        import proplib
        proplib._light(k, (0, 1.2, 3.6), "#ffd45e", 900.0, 1.0)


def cat(k, coat="#f59a3c"):
    dark, pale = "#5b3a22" if coat == "#f59a3c" else "#2f3542", "#fff1de"
    k.box((1.1, 2.0, 1.0), (0, -0.2, 1.3), coat, bevel=0.32)
    for y in (-0.7, -0.2, 0.3):
        k.box((1.13, 0.2, 0.55), (0, y, 1.56), dark, bevel=0.1)
    k.box((1.3, 1.05, 1.1), (0, 1.05, 2.05), coat, bevel=0.32)
    k.box((0.6, 0.3, 0.36), (0, 1.58, 1.8), pale, bevel=0.12)
    k.sphere(0.09, (0, 1.76, 1.92), "#f472b6", scale=(1.3, 0.8, 0.9))
    _eyes(k, 0.33, 1.56, 2.2, 0.22)
    for sx in (-1, 1):
        k.cyl(0.32, 0.7, (sx * 0.42, 0.95, 2.8), coat, r2=0.0, sides=4, bevel=0.0)
        k.cyl(0.18, 0.42, (sx * 0.42, 1.08, 2.74), "#f9a8b8", r2=0.0, sides=4, bevel=0.0)
        for z in (-0.06, 0.06):
            k.box((0.7, 0.03, 0.03), (sx * 0.62, 1.66, 1.8 + z), "#ffffff", rot=(0, sx * z * 200, 0), bevel=0.0)
    _legs(k, 0.36, (0.5, -0.85), 0.95, 0.32, coat, pale)
    t = _pivot(k, "pettail", (0, -1.1, 1.6), (20, 0, 0), wag=16.0)
    _under(t, k.box((0.24, 0.24, 1.5), (0, 0, 0.7), coat, bevel=0.1), k.box((0.26, 0.26, 0.4), (0, 0, 1.55), pale, bevel=0.1))


def unicorn(k, mane="#f472b6"):
    white, mane2 = "#fbf7ff", "#a78bfa"
    k.box((1.4, 2.7, 1.35), (0, -0.4, 2.65), white, bevel=0.4)
    k.box((0.85, 0.95, 1.7), (0, 0.95, 3.65), white, rot=(-22, 0, 0), bevel=0.3)
    k.box((0.98, 1.5, 0.95), (0, 1.75, 4.45), white, rot=(-12, 0, 0), bevel=0.3)
    k.box((0.86, 0.5, 0.65), (0, 2.45, 4.25), "#ffd9ec", bevel=0.2)
    _eyes(k, 0.38, 2.12, 4.72, 0.25)
    k.cyl(0.2, 1.25, (0, 1.75, 5.5), "#facc15", rot=(-18, 0, 0), r2=0.02, sides=8, emit=1.2, bevel=0.0)
    for sx in (-1, 1):
        k.cyl(0.18, 0.55, (sx * 0.36, 1.25, 5.1), white, r2=0.02, sides=6, bevel=0.0)
    for i in range(5):
        k.box((0.5, 0.55, 0.72), (0.12 * (-1) ** i, 1.0 - i * 0.3, 5.1 - i * 0.5), (mane, mane2)[i % 2], rot=(-25, 0, 0), bevel=0.16)
    _legs(k, 0.45, (0.6, -1.35), 2.1, 0.46, white, "#facc15", stride=3.2)
    t = _pivot(k, "pettail", (0, -1.75, 3.0), (-155, 0, 0), wag=14.0)
    _under(t, k.box((0.4, 0.4, 1.7), (0, 0, 0.8), mane, bevel=0.16), k.box((0.3, 0.3, 0.8), (0.1, 0.1, 1.6), mane2, bevel=0.12))


def dragon(k, col="#f5b82e"):
    dark = {"#f5b82e": "#d98a12", "#ef4444": "#a61b2b", "#3b82f6": "#1e4fae", "#22c55e": "#15803d"}.get(col, "#5b4a8a")
    pale = "#fff0c4"
    k.box((1.9, 1.9, 2.3), (0, -0.2, 2.0), col, bevel=0.45)
    for i in range(3):
        k.box((1.2, 0.2, 0.46), (0, 0.78, 1.35 + i * 0.6), pale, bevel=0.1)
    k.box((1.75, 1.6, 1.4), (0, 0.55, 3.75), col, bevel=0.4)
    k.box((1.25, 0.9, 0.7), (0, 1.55, 3.45), dark, bevel=0.22)
    for sx in (-1, 1):
        k.sphere(0.1, (sx * 0.3, 2.02, 3.62), "#3b1d0a")
        k.cyl(0.2, 0.85, (sx * 0.55, 0.1, 4.75), pale, rot=(28, sx * 14, 0), r2=0.03, sides=8, bevel=0.0)
        k.cyl(0.1, 0.22, (sx * 0.36, 1.95, 3.02), "#ffffff", rot=(180, 0, 0), r2=0.01, sides=6, bevel=0.0)
        k.box((0.45, 0.45, 1.0), (sx * 1.1, 0.35, 2.3), dark, rot=(35, sx * -18, 0), bevel=0.14)
        w = _pivot(k, "bugwing_" + ("L" if sx < 0 else "R"), (sx * 0.8, -0.9, 3.0), side=sx)
        _under(w, k.box((2.3, 0.16, 0.24), (sx * 1.15, 0, 0.3), dark, rot=(0, -sx * 18, 0), bevel=0.05),
               k.box((1.0, 0.1, 1.6), (sx * 0.65, 0, -0.42), "#ffe08a", rot=(0, -sx * 8, 0), bevel=0.04),
               k.box((0.9, 0.1, 1.1), (sx * 1.65, 0, 0.0), "#ffe08a", rot=(0, -sx * 22, 0), bevel=0.04))
    _eyes(k, 0.48, 1.35, 4.05, 0.28)
    for i in range(4):
        k.cyl(0.24, 0.5, (0, -1.0 + i * 0.32 - (0.15 if i < 2 else 0), 2.2 + i * 0.75), dark, r2=0.0, sides=4, bevel=0.0)
    for i, sx in enumerate((-1, 1)):
        p = _pivot(k, "deerleg_%d" % i, (sx * 0.6, 0.0, 1.0), side=sx, stride=2.6)
        _under(p, k.box((0.75, 0.85, 0.95), (0, 0, -0.42), col, bevel=0.2), k.box((0.8, 1.1, 0.32), (0, 0.2, -0.84), dark, bevel=0.1))
    t = _pivot(k, "pettail", (0, -1.0, 1.3), (-105, 0, 0), wag=14.0)
    _under(t, k.box((0.7, 0.7, 1.3), (0, 0, 0.5), col, bevel=0.2), k.box((0.45, 0.45, 1.0), (0, 0, 1.5), col, bevel=0.15),
           k.cyl(0.4, 0.6, (0, 0, 2.2), dark, r2=0.0, sides=4, bevel=0.0))


def snail(k):
    body = "#e9c77b"
    k.box((0.8, 2.5, 0.45), (0, 0.1, 0.24), body, bevel=0.2)
    k.box((0.72, 0.7, 1.0), (0, 1.2, 0.7), body, bevel=0.28)
    k.cyl(0.92, 0.72, (0, -0.35, 1.2), "#f472b6", rot=(0, 90, 0), sides=26, bevel=0.2)
    for sx in (-1, 1):
        for R, c in ((0.62, "#fbcfe8"), (0.34, "#db2777")):
            k.torus(R, 0.09, (sx * 0.38, -0.35, 1.2), c, rot=(0, 90, 0))
        k.box((0.1, 0.1, 0.75), (sx * 0.22, 1.35, 1.45), body, rot=(-8, sx * 12, 0), bevel=0.03)
        k.sphere(0.2, (sx * 0.3, 1.4, 1.85), "#ffffff", rough=0.3)
        k.sphere(0.12, (sx * 0.29, 1.55, 1.85), "#1b1210", rough=0.2)
    k.box((0.3, 0.05, 0.07), (0, 1.56, 0.72), "#7c2d12", bevel=0.02)


STYLES = ("pup", "cat", "unicorn", "dragon", "snail")


def build(k, style, arg):
    o = [a for a in arg.split(":") if a]
    if style == "pup":
        pup(k, next((a for a in o if a in ("sad", "lie")), ""), "glow" in o)
    elif style == "snail":
        snail(k)
    else:
        {"cat": cat, "unicorn": unicorn, "dragon": dragon}[style](k, *o[:1])
