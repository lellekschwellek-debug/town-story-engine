"""Town kit: detailed, textured houses and shops, trees, lamps, bushes (used by setlib/town_street.py) and animated effect
materials (fire, smoke, hologram, swirl) used by proplib.

    M = mats(night=False)
    house(B, M, style, x, y, yaw, w=13, d=11)     # style: brick | siding | plaster | shop; front faces local +y
    uv_box(B.build())                             # textures need this: world-size box UVs on every face
"""
import math
import os
import random

import bpy

import sets as S
from sets import emit_mat, hexcol, mat


# ------------------------------------------------------------------ textures
def tmat(name, kind, color, tile=6.0, rough=0.85, normal=0.9, mul=1.0):
    """Wall/roof texture (assets/textures/<kind>) x colour, on UVs in studs (see uv_box)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    uv = nt.nodes.new("ShaderNodeUVMap")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1)
    L(uv.outputs[0], mp.inputs["Vector"])
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(os.path.join(S.TEX, kind + "_col.jpg"), check_existing=True)
    L(mp.outputs[0], im.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    c = hexcol(color)
    mx.inputs[7].default_value = (c[0] * mul, c[1] * mul, c[2] * mul, 1)
    L(im.outputs["Color"], mx.inputs[6])
    L(mx.outputs[2], b.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeTexImage")
    nm.image = bpy.data.images.load(os.path.join(S.TEX, kind + "_nrm.jpg"), check_existing=True)
    nm.image.colorspace_settings.name = "Non-Color"
    L(mp.outputs[0], nm.inputs["Vector"])
    nn = nt.nodes.new("ShaderNodeNormalMap")
    nn.inputs["Strength"].default_value = normal
    L(nm.outputs["Color"], nn.inputs["Color"])
    L(nn.outputs[0], b.inputs["Normal"])
    return m


def uv_box(obs):
    """UVs in studs for every face: u runs horizontally along the face, v up the face (also up a roof slope)."""
    from mathutils import Vector
    Z = Vector((0, 0, 1))
    for ob in obs:
        me = ob.data
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            n = p.normal
            u = Z.cross(n)
            u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0))
            v = n.cross(u)
            for li in p.loop_indices:
                q = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (q.dot(u), q.dot(v))
    return obs


def poly(B, material, verts, faces):
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    vs.extend(verts)
    fs.extend(tuple(o + i for i in f) for f in faces)


def mats(night=False, red=False):
    M = dict(night=night)
    lit = "#ffb45a"
    for k, kind, c, tile, mul in (("brick0", "brick", "#c0563c", 6, 1.15), ("brick1", "brick", "#8f5a48", 6, 1.2), ("brick2", "brick", "#d9a679", 6, 1.1),
                                  ("siding0", "siding", "#7fb2d8", 6, 1.05), ("siding1", "siding", "#f0d07a", 6, 1.05), ("siding2", "siding", "#8fcfa8", 6, 1.05),
                                  ("plaster0", "plaster", "#f3e4c6", 10, 1.05), ("plaster1", "plaster", "#eab7a0", 10, 1.05),
                                  ("roof0", "shingle", "#b5492f", 5, 1.35), ("roof1", "shingle", "#46587e", 5, 1.5), ("roof2", "shingle", "#5a4a44", 5, 1.5),
                                  ("wood", "planks", "#9a6238", 5, 1.1), ("door0", "planks", "#2f7f86", 5, 1.2), ("door1", "planks", "#b3342e", 5, 1.2),
                                  ("beam", "planks", "#6a4329", 5, 1.0), ("stone", "cobble", "#a7a3a8", 5, 1.0), ("fence", "planks", "#f4f1ea", 4, 1.15)):
        M[k] = tmat("tk_" + k, kind, c, tile, mul=mul)
    M["trim"] = mat("tk_trim", "#f6f1e6", 0.6)
    M["dark"] = mat("tk_dark", "#2a2e3a", 0.5)
    M["glass"] = mat("tk_glass", "#6fa3c4" if not red else "#8a3a34", 0.06, 0.12, 0.9)
    M["lit"] = emit_mat("tk_lit", lit, 2.0 if night else 1.0)
    M["curtain"] = mat("tk_curtain", "#e9d7c0", 0.9, 0.35 if night else 0.05)
    M["leaf"] = [mat("tk_leaf%d" % i, c, 0.95, 0.03) for i, c in enumerate(("#3f8f3c", "#56a845", "#2f7a3a"))]
    M["flower"] = [mat("tk_fl%d" % i, c, 0.8, 0.15) for i, c in enumerate(("#ff5d73", "#ffd24a", "#c77dff"))]
    M["awn"] = [mat("tk_awn%d" % i, c, 0.85) for i, c in enumerate(("#d8343a", "#fff6ea", "#2d7dd2"))]
    M["metal"] = mat("tk_metal", "#39404f", 0.4)
    return M


class _At:
    """Local house frame -> world (yaw in 90 degree steps or free)."""

    def __init__(self, B, x, y, yaw):
        self.B, self.x, self.y, self.yaw = B, x, y, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def p(self, x, y, z):
        return (self.x + x * self.c - y * self.s, self.y + x * self.s + y * self.c, z)

    def box(self, c, size, m):
        self.B.box(self.p(*c), size, m, yaw=self.yaw)

    def poly(self, m, verts, faces):
        poly(self.B, m, [self.p(*v) for v in verts], faces)


def _window(A, M, r, x, z, w, h, yf, lit, shutters=None, flowers=False):
    """A real window on the front (local +y face at yf): frame, glass, bars, sill, curtains, shutters, flower box."""
    g = M["lit"] if lit else M["glass"]
    A.box((x, yf + 0.02, z), (w, 0.1, h), g)
    for sx in (-1, 1):
        A.box((x + sx * w * 0.36, yf + 0.09, z), (w * 0.24, 0.04, h * 0.94), M["curtain"])
        A.box((x + sx * (w / 2 + 0.1), yf + 0.14, z), (0.24, 0.3, h + 0.4), M["trim"])
        if shutters:
            A.box((x + sx * (w / 2 + 0.72), yf + 0.1, z), (0.95, 0.16, h + 0.25), shutters)
    A.box((x, yf + 0.14, z + h / 2 + 0.12), (w + 0.45, 0.32, 0.26), M["trim"])
    A.box((x, yf + 0.12, z), (0.12, 0.16, h), M["trim"])
    A.box((x, yf + 0.12, z + h * 0.08), (w, 0.16, 0.12), M["trim"])
    A.box((x, yf + 0.26, z - h / 2 - 0.12), (w + 0.7, 0.6, 0.2), M["trim"])
    if flowers:
        A.box((x, yf + 0.5, z - h / 2 - 0.42), (w + 0.2, 0.6, 0.45), M["beam"])
        n = int(w / 0.38)
        for i in range(n):
            px = x - w / 2 + 0.2 + i * (w - 0.2) / max(1, n - 1)
            A.box((px, yf + 0.5, z - h / 2 - 0.12), (0.36, 0.44, 0.3), M["leaf"][i % 3])
            A.box((px, yf + 0.62, z - h / 2 + 0.08), (0.22, 0.22, 0.2), M["flower"][i % 3])


def _door(A, M, x, yf, m, w=2.2, h=4.6, step=True):
    A.box((x, yf + 0.05, h / 2 + 0.35), (w, 0.2, h), m)
    for sx in (-1, 1):
        A.box((x + sx * (w / 2 + 0.16), yf + 0.12, h / 2 + 0.35), (0.34, 0.36, h + 0.1), M["trim"])
    A.box((x, yf + 0.14, h + 0.55), (w + 0.95, 0.42, 0.4), M["trim"])
    A.box((x, yf + 0.18, h - 0.55), (w * 0.62, 0.06, 0.95), M["lit"])
    A.box((x + w * 0.36, yf + 0.24, h / 2 + 0.2), (0.16, 0.16, 0.34), M["awn"][1])
    if step:
        A.box((x, yf + 0.7, 0.3), (w + 1.2, 1.4, 0.32), M["stone"])


def _gable(A, m, wall, trim, w, d, z, rise, over=0.8):
    """Pitched roof, ridge along local x; slopes face the street. Gable ends get the wall texture."""
    X, Y, t = w / 2 + over, d / 2 + over, 0.42
    k = rise / (d / 2)
    lo = z - over * k
    v = [(-X, Y, lo), (X, Y, lo), (X, 0, z + rise), (-X, 0, z + rise), (-X, -Y, lo), (X, -Y, lo)]
    up = [(a, b, c + t) for (a, b, c) in v]
    A.poly(m, up, [(0, 3, 2, 1), (4, 5, 2, 3)])                                  # tiles (outward normals)
    A.poly(trim, v + up, [(0, 1, 7, 6), (5, 4, 10, 11), (1, 2, 8, 7), (2, 5, 11, 8), (3, 0, 6, 9), (4, 3, 9, 10), (0, 3, 2, 1), (2, 3, 4, 5)])
    h = w / 2
    A.poly(wall, [(-h, d / 2, z), (-h, -d / 2, z), (-h, 0, z + rise), (h, d / 2, z), (h, -d / 2, z), (h, 0, z + rise)], [(0, 1, 2), (4, 3, 5)])
    A.box((0, 0, z + rise + t), (w + 2 * over, 0.5, 0.35), trim)


def house(B, M, style, x, y, yaw, w=13.0, d=11.0, seed=0, sign=None):
    r = random.Random(seed * 7 + 1)
    A = _At(B, x, y, yaw)
    yf = d / 2
    lit = lambda p=0.75: M["night"] and r.random() < p  # noqa: E731
    A.box((0, 0, 0.45), (w + 0.5, d + 0.5, 0.9), M["stone"])
    if style == "brick":                                # three-storey town house with a cornice and a flat roof
        body = M["brick%d" % (seed % 3)]
        H = 16.5
        A.box((0, 0, H / 2), (w, d, H), body)
        for z in (5.7, 11.0):
            A.box((0, 0, z), (w + 0.3, d + 0.3, 0.35), M["trim"])
        for (e, z, h) in ((0.5, H, 0.4), (1.1, H + 0.4, 0.5), (1.6, H + 0.85, 0.35)):
            A.box((0, 0, z), (w + e, d + e, h), M["trim"])
        for i in range(int(w / 1.1)):
            A.box((-w / 2 + 0.6 + i * 1.1, yf + 0.35, H - 0.35), (0.4, 0.5, 0.45), M["trim"])
        for z in (3.4, 8.4, 13.6):
            for px in ((-w * 0.32, 0, w * 0.32) if z > 4 else (-w * 0.32, w * 0.02)):
                _window(A, M, r, px, z, 2.0, 2.9, yf, lit(), flowers=(z == 8.4))
        _door(A, M, w * 0.32, yf, M["door%d" % (seed % 2)])
        A.box((-w * 0.3, -1, H + 2.0), (1.8, 1.8, 3.2), M["brick1"])
        A.box((-w * 0.3, -1, H + 3.7), (2.2, 2.2, 0.35), M["dark"])
    elif style == "shop":                               # a shop: big window, striped awning, sign, flat above
        body = M["brick2"] if seed % 2 else M["plaster%d" % (seed % 2)]
        H = 12.0
        A.box((0, 0, H / 2), (w, d, H), body)
        A.box((0, yf + 0.05, 2.9), (w - 0.6, 0.3, 5.0), M["beam"])
        A.box((-w * 0.14, yf + 0.22, 2.9), (w * 0.56, 0.1, 3.3), M["lit"])
        for i in range(5):
            A.box((-w * 0.38 + i * w * 0.12, yf + 0.3, 1.9), (0.7, 0.12, 0.7), (M["flower"] + M["awn"])[(i + seed) % 5])
            A.box((-w * 0.38 + i * w * 0.12, yf + 0.3, 3.2), (0.5, 0.12, 0.5), (M["awn"] + M["flower"])[(i + seed) % 5])
        for i in range(4):
            A.box((-w * 0.42 + i * w * 0.187, yf + 0.32, 2.9), (0.14, 0.14, 3.4), M["trim"])
        _door(A, M, w * 0.33, yf + 0.15, M["door%d" % (seed % 2)], h=4.0)
        n = 9
        for i in range(n):                              # awning stripes, sloping down to the street
            x0, x1 = -w / 2 + i * w / n, -w / 2 + (i + 1) * w / n
            m = M["awn"][1 if i % 2 else (0 if seed % 2 else 2)]
            A.poly(m, [(x0, yf + 0.2, 6.6), (x1, yf + 0.2, 6.6), (x1, yf + 2.6, 5.5), (x0, yf + 2.6, 5.5), (x0, yf + 2.6, 5.0), (x1, yf + 2.6, 5.0)],
                   [(0, 3, 2, 1), (3, 4, 5, 2), (0, 1, 2, 3)])
        A.box((0, yf + 0.2, 7.5), (w * 0.8, 0.35, 1.3), M["dark"])
        if sign:
            import sets_school as K
            K.text(sign, A.p(0, yf + 0.42, 7.5), 0.95, "#ffd36a", rot=(math.radians(90), 0, math.radians(180 + yaw)), emit=1.4)
        for px in (-w * 0.28, w * 0.28):
            _window(A, M, r, px, 9.8, 2.3, 2.3, yf, lit(), shutters=M["door%d" % ((seed + 1) % 2)], flowers=True)
        _gable(A, M["roof%d" % ((seed + 1) % 3)], body, M["trim"], w, d, H, 4.2)
    else:                                               # cosy two-storey house with a pitched roof
        body = M["%s%d" % (style, seed % (3 if style == "siding" else 2))]
        H = 10.5
        A.box((0, 0, H / 2), (w, d, H), body)
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.box((sx * w / 2, sy * d / 2, H / 2), (0.5, 0.5, H), M["trim"] if style == "siding" else M["beam"])
        sh = M["door%d" % (seed % 2)]
        for px in (-w * 0.3, w * 0.3):
            _window(A, M, r, px, 8.0, 1.9, 2.3, yf, lit(), shutters=sh)
        _window(A, M, r, -w * 0.26, 3.4, 2.9, 2.5, yf, lit(0.9), shutters=sh, flowers=True)
        if style == "plaster":                          # half-timbering
            for z in (5.7, H - 0.2):
                A.box((0, yf + 0.06, z), (w, 0.2, 0.45), M["beam"])
            for px in (-w * 0.02, -w * 0.5 + 0.2, w * 0.5 - 0.2):
                A.box((px, yf + 0.06, H / 2 + 2.6), (0.4, 0.2, H / 2 - 0.4), M["beam"])
        _door(A, M, w * 0.26, yf, sh)
        A.box((w * 0.26, yf + 1.4, 5.7), (4.6, 3.0, 0.3), M["trim"])                # porch
        A.box((w * 0.26, yf + 1.4, 5.95), (4.2, 2.6, 0.3), M["roof%d" % (seed % 3)])
        for sx in (-1, 1):
            A.box((w * 0.26 + sx * 2.0, yf + 2.6, 2.85), (0.32, 0.32, 5.6), M["trim"])
        _gable(A, M["roof%d" % (seed % 3)], body, M["trim"], w, d, H, 5.4)
        A.box((-w * 0.28, -d * 0.18, H + 4.6), (1.7, 1.7, 5.4), M["brick1"])
        A.box((-w * 0.28, -d * 0.18, H + 7.4), (2.1, 2.1, 0.4), M["dark"])


def tree(M, r, x, y, s=1.0):
    """A full round tree: tapered trunk and a crown of soft blobs in three greens."""
    import proplib
    k = proplib.Kit("tk_tree")
    k.root.location = (x, y, 0)
    k.root.scale = (s, s, s)
    k.cyl(0.62, 5.2, (0, 0, 2.6), "#6e4a30", r2=0.36, sides=9, rough=0.95, bevel=0)
    for a in (0.6, 2.7, 4.6):
        k.cyl(0.22, 2.6, (0.8 * math.cos(a), 0.8 * math.sin(a), 5.0), "#6e4a30", rot=(32 * -math.sin(a), 32 * math.cos(a), 0), sides=7, bevel=0)
    G = ("#4c9a3f", "#62b34a", "#3a8238", "#74c053")
    for i in range(15):
        a, R, z = r.uniform(0, 6.28), r.uniform(0.3, 2.7), r.uniform(5.2, 9.4)
        k.sphere(r.uniform(1.3, 2.1) * (1.1 - abs(z - 7) * 0.12), (R * math.cos(a), R * math.sin(a), z), G[(i + int(z > 7.6)) % 4], rough=0.95)


def bush(k, r, x, y, s=1.0):
    for i in range(5):
        k.sphere(r.uniform(0.6, 0.95) * s, (x + r.uniform(-0.8, 0.8) * s, y + r.uniform(-0.4, 0.4) * s, 0.55 * s), ("#4c9a3f", "#62b34a", "#3a8238")[i % 3], scale=(1, 1, 0.9), rough=0.95)
    for i in range(6):
        k.sphere(0.12 * s, (x + r.uniform(-1.1, 1.1) * s, y + 0.7 * s, r.uniform(0.6, 1.2) * s), ("#ff6b81", "#ffe066", "#ffffff")[i % 3], emit=0.3)


def lamp(k, x, y, sx, on):
    """An old iron street lamp; its lantern hangs over the road side (sx = -1/1 = which side of the street)."""
    c = "#2b303c"
    k.cyl(0.42, 0.9, (x, y, 0.45), c, r2=0.26, sides=10, rough=0.4)
    k.cyl(0.13, 8.4, (x, y, 4.6), c, sides=8, rough=0.4, bevel=0)
    for z in (1.4, 7.4):
        k.torus(0.17, 0.07, (x, y, z), c)
    k.box((1.5, 0.12, 0.12), (x - sx * 0.65, y, 8.7), c, bevel=0)
    k.cyl(0.42, 0.95, (x - sx * 1.25, y, 7.95), "#ffcf7a" if on else "#e9dfc6", r2=0.3, sides=6, emit=5.0 if on else 0.15, bevel=0, rot=(180, 0, 0))
    k.cyl(0.6, 0.4, (x - sx * 1.25, y, 8.6), c, r2=0.1, sides=6, bevel=0)


# ------------------------------------------------------------------ animated effect materials
def _drive(sock, expr, index=-1):
    fc = sock.driver_add("default_value", index) if index >= 0 else sock.driver_add("default_value")
    fc.driver.expression = expr


def _fx(name, build):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    def mth(op, a, b=0.0, clamp=False):
        n = N("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    def ramp(f, stops):
        n = N("ShaderNodeValToRGB")
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for q, (p, c) in zip(e, stops):
            q.position, q.color = p, hexcol(c)
        L(f, n.inputs[0])
        return n.outputs[0]

    col, alpha, strength = build(N, L, mth, ramp)
    em, tr, mx, out = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    if isinstance(col, tuple):
        em.inputs[0].default_value = col
    else:
        L(col, em.inputs[0])
    em.inputs[1].default_value = strength
    L(mth("MINIMUM", alpha, 1.0) if not isinstance(alpha, float) else alpha, mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    m["no_haze"] = True
    return m


def _uvw(N, L, scale, move=(0, 0, 0)):
    """Generated coordinates (0..1 over the object) scaled, scrolling by `move` per frame; returns (vector, x, z of 0..1)."""
    tc, mp, sp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeSeparateXYZ")
    L(tc.outputs["UV"], mp.inputs["Vector"])
    L(tc.outputs["UV"], sp.inputs[0])
    mp.inputs["Scale"].default_value = scale
    for i, v in enumerate(move):
        if v:
            _drive(mp.inputs["Location"], "frame*%f" % v, i)
    return mp.outputs[0], sp.outputs[0], sp.outputs[1]


def _noise(N, L, vec, detail=4.0, scale=1.0, dist=0.4):
    n = N("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = scale, detail, dist
    L(vec, n.inputs["Vector"])
    return n.outputs[0]


def flame_mat(name="fx_flame", stops=((0.0, "#7a0c02"), (0.3, "#e02c04"), (0.6, "#ff7a10"), (0.95, "#ffc84a")), sx=5.0, sy=2.2, speed=0.075, power=1.0, strength=2.1):
    """Licking flames on a UV quad: v = 0 at the bottom."""
    def f(N, L, mth, ramp):
        v, x, y = _uvw(N, L, (sx, sy, 1), (0, -speed, speed * 0.35))
        n = _noise(N, L, v, 5.0, 1.3, 0.8)
        edge = mth("MULTIPLY", mth("MULTIPLY", x, mth("SUBTRACT", 1.0, x)), 7.0, True)
        body = mth("SUBTRACT", mth("ADD", mth("MULTIPLY", n, 1.7), 0.22), mth("MULTIPLY", y, 1.25))
        h = mth("MULTIPLY", mth("SUBTRACT", body, 0.28), mth("MULTIPLY", edge, 1.5 * power), True)
        return ramp(h, stops), mth("MULTIPLY", h, 3.2, True), strength
    return _fx(name, f)


def smoke_mat(name="fx_smoke", c0="#8d7c69", c1="#e6d8c4", alpha=0.75, strength=0.85):
    """One soft smoke puff on a UV quad (random per object)."""
    def f(N, L, mth, ramp):
        v, x, y = _uvw(N, L, (1.7, 1.7, 1), (0.004, -0.008, 0.012))
        oi, ad = N("ShaderNodeObjectInfo"), N("ShaderNodeVectorMath")
        sc = mth("MULTIPLY", oi.outputs["Random"], 40.0)
        L(v, ad.inputs[0])
        L(sc, ad.inputs[1])
        n = _noise(N, L, ad.outputs[0], 5.0, 1.6, 0.5)
        dx, dy = mth("SUBTRACT", x, 0.5), mth("SUBTRACT", y, 0.5)
        d = mth("SQRT", mth("ADD", mth("MULTIPLY", dx, dx), mth("MULTIPLY", dy, dy)))
        rim = mth("SUBTRACT", 1.0, mth("MULTIPLY", d, 2.0), True)
        a = mth("MULTIPLY", mth("SUBTRACT", mth("ADD", mth("MULTIPLY", rim, 1.5), n), 0.72), 1.7, True)
        a = mth("MULTIPLY", a, mth("MULTIPLY", rim, 3.0, True))
        shade = mth("ADD", mth("MULTIPLY", y, 0.55), mth("SUBTRACT", mth("MULTIPLY", n, 1.2), 0.35), True)
        return ramp(shade, ((0.1, c0), (0.8, c1))), mth("MULTIPLY", a, alpha), strength
    return _fx(name, f)


def aura_mat(name="fx_aura", c0="#ff8a00", c1="#ffd870", strength=2.0):
    """Rising energy on an open cylinder: u around, v up."""
    def f(N, L, mth, ramp):
        v, x, y = _uvw(N, L, (14, 1.6, 1), (0, -0.05, 0.02))
        n = _noise(N, L, v, 4.0, 1.0, 0.6)
        fade = mth("MULTIPLY", mth("SUBTRACT", 1.0, y), mth("MULTIPLY", y, 9.0, True))
        a = mth("MULTIPLY", mth("SUBTRACT", mth("ADD", n, mth("MULTIPLY", fade, 0.38)), 0.60), 3.0, True)
        a = mth("MULTIPLY", a, fade)
        return ramp(a, ((0.0, c0), (0.75, c1))), mth("MULTIPLY", a, 0.27), strength
    return _fx(name, f)


def swirl_mat(name="fx_swirl", stops=((0.0, "#0a0006"), (0.45, "#5a0620"), (0.68, "#ff2a18"), (0.95, "#ffd08a")), strength=3.0, spin=0.05):
    """A spinning spiral galaxy on a UV disc (the portal)."""
    def f(N, L, mth, ramp):
        tc, sp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
        L(tc.outputs["UV"], sp.inputs[0])
        dx, dy = mth("SUBTRACT", sp.outputs[0], 0.5), mth("SUBTRACT", sp.outputs[1], 0.5)
        d = mth("SQRT", mth("ADD", mth("MULTIPLY", dx, dx), mth("MULTIPLY", dy, dy)))
        ang = N("ShaderNodeMath")
        ang.operation = "ARCTAN2"
        L(dy, ang.inputs[0])
        L(dx, ang.inputs[1])
        t = N("ShaderNodeValue")
        fc = t.outputs[0].driver_add("default_value")
        fc.driver.expression = "frame*%f" % spin
        tw = mth("ADD", mth("ADD", ang.outputs[0], mth("MULTIPLY", mth("LOGARITHM", mth("ADD", d, 0.02), 2.718), 2.4)), t.outputs[0])
        cv = N("ShaderNodeCombineXYZ")
        L(mth("MULTIPLY", mth("COSINE", tw), 1.4), cv.inputs[0])
        L(mth("MULTIPLY", mth("SINE", tw), 1.4), cv.inputs[1])
        L(mth("MULTIPLY", d, 5.0), cv.inputs[2])
        n = _noise(N, L, cv.outputs[0], 6.0, 1.5, 0.7)
        arms = mth("ADD", mth("MULTIPLY", mth("SINE", mth("MULTIPLY", tw, 4.0)), 0.16), n)
        g = mth("ADD", mth("MULTIPLY", arms, 1.05), mth("MULTIPLY", mth("SUBTRACT", d, 0.28), 0.9))
        core = mth("MULTIPLY", mth("SUBTRACT", d, 0.035), 9.0, True)
        return ramp(mth("MULTIPLY", g, core, True), stops), mth("MULTIPLY", mth("SUBTRACT", 0.5, d), 26.0, True), strength
    return _fx(name, f)


def holo_mat(name, color, alpha=0.8, strength=1.0):
    """See-through hologram glass with moving scan lines."""
    def f(N, L, mth, ramp):
        v, x, y = _uvw(N, L, (1, 1, 1))
        t = N("ShaderNodeValue")
        t.outputs[0].driver_add("default_value").driver.expression = "frame*0.012"
        ln = mth("ADD", mth("MULTIPLY", mth("SINE", mth("MULTIPLY", mth("ADD", y, t.outputs[0]), 190.0)), 0.5), 0.5)
        band = mth("FRACT", mth("SUBTRACT", y, mth("MULTIPLY", t.outputs[0], 0.8)))
        sweep = mth("MULTIPLY", mth("SUBTRACT", band, 0.86), 7.0, True)
        k = mth("ADD", mth("ADD", 0.12, mth("MULTIPLY", ln, 0.07)), mth("ADD", mth("MULTIPLY", sweep, 0.35), mth("MULTIPLY", y, 0.12)))
        dark = tuple(hexcol(color)[i] * 0.012 for i in range(3)) + (1,)
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        L(k, n.inputs[0])
        n.inputs[6].default_value, n.inputs[7].default_value = dark, tuple(v * 0.24 for v in hexcol(color)[:3]) + (1,)
        return n.outputs[2], mth("ADD", max(alpha, 0.97), mth("MULTIPLY", sweep, 0.1)), strength
    return _fx(name, f)


def halo_mat(name, color, alpha=0.5, strength=1.6):
    """A soft round glow on a UV quad."""
    def f(N, L, mth, ramp):
        v, x, y = _uvw(N, L, (1, 1, 1))
        dx, dy = mth("SUBTRACT", x, 0.5), mth("SUBTRACT", y, 0.5)
        d = mth("SQRT", mth("ADD", mth("MULTIPLY", dx, dx), mth("MULTIPLY", dy, dy)))
        a = mth("SUBTRACT", 1.0, mth("MULTIPLY", d, 2.0), True)
        return hexcol(color), mth("MULTIPLY", mth("MULTIPLY", a, a), alpha), strength
    return _fx(name, f)


def quad(name, w, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), billboard=False, flat=False):
    """A UV-mapped rectangle standing up in x/z (front +y); flat = lying on the floor; billboard = always faces the camera."""
    me = bpy.data.meshes.new(name)
    vs = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)] if (billboard or flat) else \
        [(w / 2, 0, -h / 2), (-w / 2, 0, -h / 2), (-w / 2, 0, h / 2), (w / 2, 0, h / 2)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    ob.visible_shadow = False
    if billboard and bpy.context.scene.camera:
        c = ob.constraints.new("COPY_ROTATION")
        c.target = bpy.context.scene.camera
    return ob


def tube(name, r0, r1, h, m, parent=None, loc=(0, 0, 0), sides=28):
    """An open cylinder with UVs (u around, v up) for the aura."""
    vs, fs, uvs = [], [], []
    for i in range(sides + 1):
        a = 2 * math.pi * i / sides
        vs += [(r0 * math.cos(a), r0 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), h)]
    for i in range(sides):
        fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        uvs += [(i / sides, 0), ((i + 1) / sides, 0), ((i + 1) / sides, 1), (i / sides, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate(uvs):
        uv.data[i].uv = c
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location, ob.visible_shadow = parent, loc, False
    return ob
