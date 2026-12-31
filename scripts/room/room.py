"""
The ROLLIN room as a 3D model, for "Look inside" and "Will it fit". Blender 5:
  blender -b -P room.py -- spin <games | club> <first> <last> <count> <pixels> <samples> <folder>   the room turning, on black
  blender -b -P room.py -- fit <room | yard | drive | hall | lot> <pixels> <samples> <file.png>       the room among white models
Size of the room in metres: W, D, H below.
"""
import json
import math
import os
import random
import re
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../tent")
from common import *  # noqa

args = sys.argv[sys.argv.index("--") + 1 :]
view, what = args[0], args[1]
club = what == "club"
s = reset()
rnd = random.Random(3)
W, D, H = 6.0, 4.8, 3.3
WARM, VIOLET, PINK, BLUE = (1, 0.52, 0.17), (0.45, 0.14, 1), (1, 0.12, 0.5), (0.12, 0.25, 1)
ROOM = []  # everything that belongs to the room


def keep(o):
    ROOM.append(o)
    return o


def bump(m, scale, strength, distance, stretch=(1, 1, 1), detail=4):
    t, n, l, b = nodes(m)
    co, mp, no, bp = (n.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "Bump"))
    mp.inputs["Scale"].default_value = stretch
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, detail
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = strength, distance
    l.new(co.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], no.inputs["Vector"]); l.new(no.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    return m


def lathe(name, profile, m, loc=(0, 0, 0), seg=64):
    vs = [(r * math.cos(math.tau * i / seg), r * math.sin(math.tau * i / seg), z) for r, z in profile for i in range(seg)]
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(profile) - 1) for i in range(seg)]
    o = mesh(name, vs, fs, m, True)
    o.location = loc
    o.data.shade_smooth()
    o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o


def skin(name, fn, nu, nv, m):
    vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return mesh(name, vs, fs, m, True)


def logo(width, m):
    """The logo from public/brand, as flat glowing letters. Returns the object, centred on its middle, reading along x and z."""
    svg = open(HERE + "/../../public/brand/rollin-logo.svg").read()
    x0, y0, w, h = map(float, re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    k = width / w
    c = bpy.data.curves.new("logo", "CURVE")
    c.dimensions, c.fill_mode, c.extrude, c.resolution_u = "2D", "BOTH", 0.012, 8
    P = lambda a, b: Vector(((float(a) - x0 - w / 2) * k, -(float(b) - y0 - h / 2) * k, 0))
    for path in re.findall(r' d="([^"]+)"', svg):
        for sub in path.split("Z"):
            q = [(a, re.findall(r"-?[\d.]+", b)) for a, b in re.findall(r"([MLC])([^MLC]*)", sub)]
            if not q:
                continue
            pts = [[None, P(*q[0][1][:2]), None]]  # left handle, point, right handle
            for a, v in q[1:]:
                if a == "L":
                    e = P(*v[:2]); pts[-1][2] = pts[-1][1].lerp(e, 1 / 3); pts.append([pts[-1][1].lerp(e, 2 / 3), e, None])
                else:
                    pts[-1][2] = P(*v[0:2]); pts.append([P(*v[2:4]), P(*v[4:6]), None])
            if (pts[-1][1] - pts[0][1]).length < 1e-5 and len(pts) > 1:
                pts[0][0] = pts.pop()[0]
            else:
                pts[-1][2] = pts[-1][1].lerp(pts[0][1], 1 / 3); pts[0][0] = pts[-1][1].lerp(pts[0][1], 2 / 3)
            sp = c.splines.new("BEZIER")
            sp.bezier_points.add(len(pts) - 1)
            sp.use_cyclic_u = True
            for b, (l_, p, r_) in zip(sp.bezier_points, pts):
                b.handle_left_type = b.handle_right_type = "FREE"
                b.co, b.handle_left, b.handle_right = p, l_ or p, r_ or p
    c.materials.append(m)
    o = link(bpy.data.objects.new("logo", c))
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


# ───────── the shell ─────────
black = bump(mat("black", (0.013, 0.013, 0.015), 0.42, coat=0.1), 45, 0.06, 0.002)
soft = mat("soft black", (0.02, 0.02, 0.022), 0.7)
line = mat("line", (0, 0, 0), emit=WARM, strength=6.5 if view == "spin" else 2.6)
sign = mat("sign", (0.9, 0.7, 0.45), emit=(1, 0.74, 0.44), strength=3.0 if view == "spin" else 1.6)
T, POST, FAS = 0.12, 0.26, 0.92  # wall, front posts, the board over the opening
keep(box("plinth", (0, D / 2, 0.06), (W, D, 0.12), black, 0.01))
keep(box("roof", (0, D / 2, H - 0.06), (W, D, 0.12), black, 0.012))
keep(box("back", (0, D - T / 2, H / 2), (W, T, H - 0.02), black, 0.01))
for x in (-1, 1):
    keep(box("side", (x * (W / 2 - T / 2), D / 2, H / 2), (T, D, H - 0.02), black, 0.01))
    for i in range(38):
        keep(box("rib", (x * (W / 2 + 0.012), 0.26 + i * 0.12, H / 2), (0.03, 0.055, H - 0.22), black, 0.006))
    keep(box("post", (x * (W / 2 - POST / 2), 0.09, H / 2), (POST, 0.18, H - 0.02), black, 0.012))
keep(box("board", (0, 0.09, H - FAS / 2 - 0.01), (W, 0.18, FAS), black, 0.012))
e, y = 0.1, -0.006
keep(tube("line", [(-W / 2 + e, y, 0.12), (-W / 2 + e, y, H - e), (W / 2 - e, y, H - e), (W / 2 - e, y, 0.12)], 0.011, line))
keep(tube("line", [(-W / 2 + e, y, H - FAS + 0.04), (W / 2 - e, y, H - FAS + 0.04)], 0.011, line))
g = keep(logo(2.15, sign))
g.location = (0, -0.012, H - FAS / 2 + 0.0)

# ───────── inside ─────────
IW, IH, F0 = W / 2 - T, 2.92, 0.12  # half width, ceiling, floor
plank = mat("plank", (0.052, 0.045, 0.040), 0.30, coat=0.15)
t, n, l, b = nodes(plank)
co, br, bp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexBrick"), n.new("ShaderNodeBump")
br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1, 0.003, 1.2, 0.17
br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (0.062, 0.052, 0.045, 1), (0.040, 0.035, 0.032, 1), (0.01, 0.01, 0.01, 1)
l.new(co.outputs["Object"], br.inputs["Vector"]); l.new(br.outputs["Color"], b.inputs["Base Color"])
keep(box("floor", (0, D / 2, F0 + 0.004), (IW * 2, D - 0.2, 0.01), plank))
inner = mat("inner", (0.17, 0.13, 0.16) if club else (0.022, 0.021, 0.022), 0.65)
keep(box("ceiling", (0, D / 2 + 0.05, IH), (IW * 2, D - 0.3, 0.03), inner))
keep(box("inback", (0, D - T - 0.02, H / 2), (IW * 2, 0.03, H - 0.4), inner))
for x in (-1, 1):
    keep(box("inside", (x * (IW - 0.015), D / 2 + 0.05, H / 2), (0.03, D - 0.3, H - 0.4), inner))
    for i in range(1, 5):
        keep(box("joint", (x * (IW - 0.031), 0.3 + i * 0.88, H / 2), (0.004, 0.012, H - 0.4), soft))
    keep(tube("line", [(x * (IW - 0.05), 0.9, IH - 0.06), (x * (IW - 0.05), D - 0.55, IH - 0.06), (x * (IW - 0.05), D - 0.55, F0)], 0.010, line))
SW, SH, SZ = 3.95, 2.22, 0.45
SY = D - T - 0.10
keep(box("frame", (0, SY + 0.02, SZ + SH / 2), (SW + 0.26, 0.07, SH + 0.26), soft, 0.01))
pic = mat("screen", (0, 0, 0), 0.6)
t, n, l, b = nodes(pic)
im = n.new("ShaderNodeTexImage"); im.extension = "EXTEND"
im.image = bpy.data.images.load(f"{HERE}/screens/{'party' if club else 'golf'}.jpg")
hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.3 if view == "spin" else 1.0
l.new(im.outputs[0], hs.inputs["Color"]); l.new(hs.outputs[0], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value = (1.5 if club else 1.15) if view == "spin" else 1.2
keep(grid("screen", [(-SW / 2, SY - 0.02, SZ), (SW / 2, SY - 0.02, SZ), (SW / 2, SY - 0.02, SZ + SH), (-SW / 2, SY - 0.02, SZ + SH)], 2, 2, pic))
lamp = mat("lamp", (0, 0, 0), emit=(1, 0.72, 0.42), strength=9)
for x in (-1.7, 0, 1.7):
    for y in (1.1, 2.7):
        o = keep(lathe("lamp", [(0, 0), (0.055, 0)], lamp, (x, y, IH - 0.017), 32)); o.rotation_euler = (math.pi, 0, 0)

cloth = mat("curtain", (0.80, 0.75, 0.68), 0.85)
nodes(cloth)[3].inputs["Subsurface Weight"].default_value = 0.08
for x in (-1, 1):
    def fold(u, v, x=x):
        z = F0 + 0.02 + (H - FAS + 0.08 - F0) * v
        wide = 0.30 + 0.62 * max(0, (v - 0.42) / 0.58) ** 1.5 + 0.10 * max(0, (0.42 - v) / 0.42) ** 0.8
        q = u * 15 * math.tau / 2
        return (x * (IW - 0.02 - wide * u), 0.36 +  # wide at the top, drawn in at the tie
                 0.045 * math.sin(q * 2 + math.sin(v * 4) * 0.4) * (0.6 + 0.4 * v), z)
    keep(skin("curtain", fold, 300, 60, cloth))

# plants in black pots, one at each side of the opening
leaf = mat("leaf", (0.07, 0.17, 0.028), 0.42, coat=0.15)
nodes(leaf)[3].inputs["Subsurface Weight"].default_value = 0.1
def palm(loc, seed, m, size=1.0):
    q = random.Random(seed)
    vs, fs = [], []
    for k in range(17):
        a, lean, high = k * 2.4 + q.uniform(-0.3, 0.3), q.uniform(0.25, 0.75) * size, q.uniform(0.75, 1.15) * size
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        spine = [out * lean * (i / 15) ** 1.7 + Vector((0, 0, high * math.sin(min(1, i / 15 * 1.02) * 1.75) / math.sin(1.571))) for i in range(16)]
        for i in range(4, 16):
            p, d = spine[i], (spine[i] - spine[i - 1]).normalized()
            size_ = 0.30 * size * math.sin(math.pi * min(1, (i - 2) / 14.5)) ** 0.7 + 0.03
            for sgn in (-1, 1):
                tip = p + (side * sgn * 0.85 + d * 0.75 + Vector((0, 0, -0.18))).normalized() * size_
                w = d * 0.017 * size
                mid = p.lerp(tip, 0.45) + Vector((0, 0, 0.012))
                i0 = len(vs)
                vs += [tuple(p - w * 0.4), tuple(p + w * 0.4), tuple(mid + w), tuple(mid - w), tuple(tip)]
                fs += [(i0, i0 + 1, i0 + 2, i0 + 3), (i0 + 3, i0 + 2, i0 + 4)]
    o = mesh("palm", vs, fs, m); o.location = loc
    return o
pot = mat("pot", (0.016, 0.016, 0.017), 0.38, coat=0.2)
for x in (-1, 1):
    keep(lathe("pot", [(0.0, 0), (0.235, 0), (0.245, 0.01), (0.255, 0.72), (0.25, 0.73), (0.225, 0.73), (0.222, 0.66), (0.0, 0.66)], pot, (x * (W / 2 - 0.05), -0.42, 0)))
    keep(palm((x * (W / 2 - 0.05), -0.42, 0.6), 4 + x, leaf))

# speakers on stands, for both
case = mat("case", (0.014, 0.014, 0.015), 0.5)
cone = mat("cone", (0.035, 0.035, 0.038), 0.4)
glow = mat("glow", (0, 0, 0), emit=VIOLET if club else WARM, strength=10)
for x in (-1, 1):
    X, Y = x * 2.42, 3.75
    keep(box("speaker", (X, Y, 1.86), (0.36, 0.34, 0.66), case, 0.03))
    for z, r in ((1.72, 0.135), (2.04, 0.06)):
        o = keep(ball("cone", (X, Y - 0.168, z), r, cone, 40)); o.scale = (1, 0.18, 1)
        keep(tube("ring", [(X + math.cos(a) * r, Y - 0.172, z + math.sin(a) * r) for a in [math.tau * i / 48 for i in range(48)]], 0.007, soft, True))
    keep(tube("stand", [(X, Y, F0), (X, Y, 1.56)], 0.02, case))
    for a in (0.5, 2.6, 4.7):
        keep(tube("leg", [(X, Y, F0 + 0.45), (X + math.cos(a) * 0.3, Y + math.sin(a) * 0.3, F0 + 0.015)], 0.011, case))

SPOTS = {"screen": (0, SY - 0.05, 1.9), "speakers": (2.42, 3.55, 1.9)}
if not club:
    grass = bump(mat("grass", (0.075, 0.20, 0.028), 0.9), 150, 1.0, 0.02, detail=6)
    keep(box("turf", (0, 1.75, F0 + 0.035), (3.5, 1.75, 0.055), grass, 0.012))
    blade = mat("blade", (0.11, 0.29, 0.04), 0.7)
    vs, fs = [], []
    rng = np.random.default_rng(2)
    for _ in range(26000):
        x, y, a, h = rng.uniform(-1.74, 1.74), rng.uniform(0.89, 2.61), rng.uniform(0, math.tau), rng.uniform(0.012, 0.026)
        cx, cy, z, i = math.cos(a) * 0.0045, math.sin(a) * 0.0045, F0 + 0.06, len(vs)
        vs += [(x - cx, y - cy, z), (x + cx, y + cy, z), (x + rng.uniform(-0.012, 0.012), y + rng.uniform(-0.012, 0.012), z + h)]
        fs.append((i, i + 1, i + 2))
    keep(mesh("blades", vs, fs, blade))
    white = mat("ball", (0.92, 0.92, 0.9), 0.25, coat=0.5)
    keep(ball("golfball", (0.55, 1.7, F0 + 0.135), 0.034, white, 40))
    keep(tube("tee", [(0.55, 1.7, F0 + 0.06), (0.55, 1.7, F0 + 0.105)], 0.009, mat("tee", (0.8, 0.55, 0.3), 0.5)))
    keep(box("projector", (0, 1.9, IH - 0.27), (0.44, 0.34, 0.15), mat("projector", (0.62, 0.62, 0.6), 0.4), 0.025))
    keep(tube("arm", [(0, 1.9, IH - 0.2), (0, 1.9, IH)], 0.02, soft))
    # a golf bag
    hide = mat("hide", (0.018, 0.018, 0.02), 0.4, coat=0.2)
    trim = mat("trim", (0.75, 0.72, 0.66), 0.5)
    steel = mat("steel", (0.65, 0.65, 0.67), 0.22, 1.0)
    bx, by = -2.12, 1.5
    keep(lathe("bag", [(0.0, 0), (0.145, 0), (0.155, 0.03), (0.15, 0.09), (0.14, 0.10), (0.15, 0.45), (0.145, 0.76), (0.155, 0.80), (0.155, 0.90), (0.145, 0.91), (0.13, 0.88), (0, 0.86)], hide, (bx, by, F0)))
    keep(box("pocket", (bx + 0.03, by - 0.135, F0 + 0.36), (0.18, 0.09, 0.42), hide, 0.035))
    for z in (0.79, 0.905, 0.095):
        keep(tube("trim", [(bx + math.cos(a) * 0.156, by + math.sin(a) * 0.156, F0 + z) for a in [math.tau * i / 48 for i in range(48)]], 0.005, trim, True))
    for i in range(9):
        a, r = i * 2.4, 0.03 + 0.07 * (i % 3) / 2
        x, y, h = bx + math.cos(a) * r, by + math.sin(a) * r, 1.05 + 0.045 * (i % 5)
        keep(tube("club", [(x, y, F0 + 0.8), (x + math.cos(a) * 0.03, y + math.sin(a) * 0.03, F0 + h)], 0.006, steel))
        if i % 4 == 0:
            o = keep(ball("wood", (x + math.cos(a) * 0.04, y - 0.03, F0 + h + 0.01), 0.058, case, 24)); o.scale = (1, 0.8, 0.62)
        else:
            keep(box("iron", (x + math.cos(a) * 0.04, y - 0.02, F0 + h + 0.015), (0.075, 0.018, 0.05), steel, 0.008, (0, 0.5, a)))
    # the scoreboard stand
    kx, ky = 2.05, 1.65
    face = mat("face", (0, 0, 0), emit=(0.25, 0.55, 1), strength=1.0)
    parts = [box("stand", (0, 0, 0.55), (0.42, 0.10, 1.1), hide, 0.02), box("face", (0, -0.054, 0.80), (0.33, 0.006, 0.44), face)]
    parts.append(tube("line", [(-0.19, -0.055, 0.03), (-0.19, -0.055, 1.07), (0.19, -0.055, 1.07), (0.19, -0.055, 0.03)], 0.006, line))
    bar = mat("bar", (0, 0, 0), emit=(1, 1, 1), strength=1.4)
    for i in range(5):
        parts.append(box("row", (-0.04 - 0.012 * i, -0.059, 0.94 - i * 0.07), (0.17 - 0.024 * i, 0.003, 0.022), bar))
        parts.append(box("row", (0.12, -0.059, 0.94 - i * 0.07), (0.045, 0.003, 0.022), bar))
    q = link(bpy.data.objects.new("kiosk", None))
    for o in parts:
        o.parent = q; keep(o)
    q.location, q.rotation_euler = (kx, ky, F0), (-0.16, 0, -0.42)
    SPOTS |= {"turf": (-0.5, 1.4, F0 + 0.10), "scores": (kx - 0.02, ky - 0.12, 1.0)}
else:
    glass = mat("mirror", (0.95, 0.95, 0.97), 0.05, 1.0)
    core = mat("core", (0.02, 0.02, 0.025), 0.5)
    C, R, rows = Vector((0, 1.75, 2.02)), 0.32, 30
    vs, fs = [], []
    for j in range(rows):
        a0, a1 = math.pi * (j + 0.05) / rows, math.pi * (j + 0.95) / rows
        num = max(4, round(2 * rows * math.sin((a0 + a1) / 2)))
        for i in range(num):
            b0, b1 = math.tau * (i + 0.05) / num, math.tau * (i + 0.95) / num
            q = [Vector((math.sin(u) * math.cos(v), math.sin(u) * math.sin(v), math.cos(u))) for u, v in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
            mid = sum(q, Vector()) / 4
            tilt = Vector((rnd.gauss(0, 0.12), rnd.gauss(0, 0.12), rnd.gauss(0, 0.12)))
            k = len(vs)
            vs += [tuple(C + p * R + mid * (p - mid).dot(tilt) * R) for p in q]
            fs.append((k, k + 1, k + 2, k + 3))
    mirrors = keep(mesh("mirrors", vs, fs, glass)); keep(ball("core", C, R * 0.98, core, 48))
    keep(tube("cord", [C + Vector((0, 0, R)), (0, C.y, IH)], 0.012, core)); keep(lathe("cap", [(0, 0), (0.09, 0), (0.09, 0.04), (0, 0.04)], core, (0, C.y, IH - 0.055)))
    dots = []
    for c, k in ((VIOLET, 5), (PINK, 3), ((0.85, 0.72, 1), 2.6), (WARM, 2.2)):
        m = bpy.data.materials.new("dot"); m.use_nodes = True
        t = m.node_tree; t.nodes.remove(t.nodes["Principled BSDF"])
        at, em, tr, mx, pw = (t.nodes.new("ShaderNode" + q) for q in ("Attribute", "Emission", "BsdfTransparent", "MixShader", "Math"))
        at.attribute_name = "soft"; pw.operation = "POWER"; pw.inputs[1].default_value = 1.4
        em.inputs[0].default_value, em.inputs[1].default_value = (*c, 1), k
        t.links.new(at.outputs["Fac"], pw.inputs[0]); t.links.new(pw.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes["Material Output"].inputs["Surface"])
        dots.append(m)
    for i in range(620):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        best = None
        for ax, lo, hi in ((0, -IW + 0.032, IW - 0.032), (1, None, SY - 0.03), (2, F0 + 0.011, IH - 0.018)):
            lim = hi if d[ax] > 0 else lo
            if lim is None or abs(d[ax]) < 1e-3:
                continue
            k = (lim - C[ax]) / d[ax]
            if k > 0 and (best is None or k < best[0]):
                best = (k, ax)
        if not best:
            continue
        k, ax = best
        p = C + d * k
        if p.y < 0.45 or (ax == 1 and abs(p.x) < SW / 2 + 0.13) or (ax == 2 and d.z < 0 and rnd.random() < 0.35):
            continue
        nrm = Vector((0, 0, 0)); nrm[ax] = -1 if d[ax] > 0 else 1
        size = 0.030 + 0.013 * k
        o = keep(mesh("dot", [(0, 0, 0)] + [(math.cos(math.tau * i / 14) * size, math.sin(math.tau * i / 14) * size, 0) for i in range(14)], [(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)], rnd.choice([dots[0], dots[0], *dots])))
        o.data.attributes.new("soft", "FLOAT", "POINT").data.foreach_set("value", [1.0] + [0.0] * 14)
        o.location = p + nrm * 0.004
        way = d - nrm * d.dot(nrm)
        o.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
        o.scale = (1.5, 0.8, 1) if way.length > 0.6 else (1, 1, 1)
        o.visible_shadow = False
    # a microphone on its stand, out on the floor
    chrome = mat("chrome", (0.75, 0.75, 0.78), 0.2, 1.0)
    mx, my = -0.95, 1.35
    keep(lathe("base", [(0, 0), (0.15, 0), (0.15, 0.015), (0.03, 0.03), (0.012, 0.04), (0.012, 1.42), (0, 1.42)], case, (mx, my, F0 + 0.01)))
    keep(tube("mic", [(mx, my + 0.05, 1.50), (mx, my - 0.09, 1.60)], 0.017, case)); keep(ball("grille", (mx, my - 0.115, 1.618), 0.036, chrome, 32))
    SPOTS |= {"ball": tuple(C), "mic": (mx, my - 0.115, 1.618)}

# ───────── the room turning, on black ─────────
if view == "spin":
    first, last, count, px, spp, folder = float(args[2]), float(args[3]), int(args[4]), int(args[5]), int(args[6]), args[7]
    stage = bump(mat("stage", (0.010, 0.010, 0.012), 0.24), 6, 0.04, 0.004)
    box("stage", (0, 0, -0.01), (60, 60, 0.02), stage)
    background((0.02, 0.022, 0.03), 0.25)
    only = bpy.data.collections.new("room")
    for o in ROOM:
        only.objects.link(o)
    for x in (-1, 1):  # edges of light along the walls and the roof, kept off the floor
        o = light("AREA", (x * 9, 2, 4.6), 560, (0.72, 0.82, 1), 3, (x * 2.8, 2.2, 1.8))
        o.light_linking.receiver_collection = only
    light("AREA", (0, -7, 7.5), 170, (1, 0.93, 0.86), 4, (0, 0, 1.6), glossy=False)
    light("AREA", (0, 1.6, 2.6), 30 if club else 105, (0.8, 0.55, 1) if club else (1, 0.84, 0.66), 2.6, (0, 1.7, 0), glossy=False)
    for x in (-1, 1):  # lights on the plants and the curtains
        light("SPOT", (x * 1.6, -2.4, 1.9), 130, (1, 0.78, 0.52), 0.15, (x * 2.8, 0.0, 1.0), 0.75, 0.9, glossy=False)
        light("AREA", (x * 2.35, 0.05, 2.3), 9, (1, 0.70, 0.42), 0.3, (x * 2.45, 0.4, 0.9), glossy=False)
    if club:
        shine = bpy.data.collections.new("shine"); shine.objects.link(mirrors)
        for q, c, e in (((-1.6, -2.5, 3.4), (0.75, 0.5, 1), 260), ((1.9, -2.2, 1.0), (1, 0.45, 0.75), 160), ((0.2, -3.4, 0.6), (1, 0.8, 0.6), 90)):  # only the mirror ball sees these
            light("AREA", q, e, c, 1.3, (0, 1.75, 2.02)).light_linking.receiver_collection = shine
        light("AREA", (-2.3, 2.2, 0.5), 60, PINK, 1.2, (-2.8, 3.2, 2), glossy=False)
        light("AREA", (2.3, 2.2, 0.5), 60, VIOLET, 1.2, (2.8, 3.2, 2), glossy=False)
        for x, c in ((-1.6, PINK), (1.6, BLUE), (0.2, VIOLET)):
            light("SPOT", (x, 0.7, 2.75), 90, c, 0.05, (0, 1.75, 2.02), 0.5, 0.4)
    s.render.use_persistent_data = True
    aim, far, high, lens = Vector((0, 1.7, 1.42)), 12.7, 1.74, 50
    from bpy_extras.object_utils import world_to_camera_view

    track = {k: [] for k in SPOTS}
    for i in range(count):
        a = math.radians(first + (last - first) * i / max(1, count - 1))
        pos = Vector((aim.x + math.sin(a) * far, aim.y - math.cos(a) * far, high))
        cam = camera(tuple(pos), tuple(aim), lens)
        bpy.context.view_layer.update()
        dep = bpy.context.evaluated_depsgraph_get()
        for k, p in SPOTS.items():
            p = Vector(p)
            c = world_to_camera_view(s, cam, p)
            way = p - pos
            hit, where, *_ = s.ray_cast(dep, pos, way.normalized(), distance=way.length - 0.42)
            track[k].append([round(c.x, 4), round(1 - c.y, 4), 0 if hit else 1])
        render(f"{folder}/{what}-{i:02d}.png", px, round(px * 0.84), spp, "AgX - Medium High Contrast", 0.25)
    json.dump(track, open(f"{folder}/{what}.json", "w"))


# ───────── the room among white models of places, on nothing ─────────
if view == "fit":
    px, spp, out = int(args[2]), int(args[3]), args[4]
    clay = mat("clay", (0.80, 0.795, 0.78), 0.9)
    dim = mat("dim", (0.50, 0.50, 0.49), 0.9)  # windows, wheels, doors
    lawn = bump(mat("lawn", (0.74, 0.745, 0.72), 1.0), 26, 0.9, 0.05, detail=8)
    road = mat("road", (0.60, 0.60, 0.595), 0.95)
    place = []
    add = lambda o: (place.append(o), o)[1]
    X0, X1, Y0, Y1 = -6.0, 6.0, -4.4, 6.1
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2

    def slab(m):
        add(box("slab", (cx, cy, -0.16), (X1 - X0, Y1 - Y0, 0.32), m, 0.05))

    def tree(x, y, h, seed):
        q = random.Random(seed)
        add(tube("trunk", [(x, y, 0), (x + 0.05, y, h * 0.6)], 0.09, clay))
        for i in range(7):
            a, r = q.uniform(0, math.tau), q.uniform(0.2, 0.62)
            o = add(ball("crown", (x + math.cos(a) * r, y + math.sin(a) * r, h * q.uniform(0.55, 0.92)), q.uniform(0.55, 0.85), clay, 40))
            from mathutils import noise
            for v in o.data.vertices:
                v.co += v.co.normalized() * 0.11 * noise.noise(v.co * 3.4 + Vector((i * 7, seed, 0)))

    def person(x, y, h=1.72):
        k = h / 1.72
        add(lathe("person", [(0, 0), (0.13 * k, 0), (0.135 * k, 0.02), (0.17 * k, 0.75 * k), (0.215 * k, 1.22 * k), (0.19 * k, 1.36 * k), (0.07 * k, 1.44 * k), (0, 1.45 * k)], clay, (x, y, 0), 40))
        add(ball("face", (x, y, 1.59 * k), 0.125 * k, clay, 32))

    def car(x, y, turn=0.0):
        L_, parts = 4.35, []
        belt = lambda t: 0.62 + 0.22 * min(1, t / 0.16) ** 0.6 + 0.06 * t - 0.10 * max(0, (t - 0.93) / 0.07) ** 2
        def body(u, v):
            a, end = math.tau * u, min(1, (1 - abs(2 * v - 1)) * 11) ** 0.4
            c, q = math.cos(a), math.sin(a)
            z0, z1 = 0.26, belt(v)
            half = 0.89 * (0.80 + 0.20 * end)
            return (half * math.copysign(abs(c) ** 0.32, c), (v - 0.5) * L_, (z0 + z1) / 2 + (z1 - z0) / 2 * (0.72 + 0.28 * end) * math.copysign(abs(q) ** 0.4, q))
        def cabin(u, v):
            a = math.tau * u
            c, q = math.cos(a), math.sin(a)
            up = 0.5 + 0.5 * math.copysign(abs(q) ** 0.45, q)
            t = 0.27 + 0.61 * v + (0.5 - v) * 0.26 * up
            top = 1.46 - 0.10 * abs(2 * v - 1) ** 3
            z = 0.78 + (top - 0.78) * up * min(1, (1 - abs(2 * v - 1)) * 60 + 0.0)
            return ((0.80 - 0.16 * up) * math.copysign(abs(c) ** 0.35, c), (t - 0.5) * L_, z)
        for f, nv, m in ((body, 60, clay), (cabin, 40, clay)):
            parts.append(skin("car", f, 72, nv, m))
        for sx in (-1, 1):
            for wy in (-1.33, 1.36):
                parts.append(tube("wheel", [(sx * 0.70, wy, 0.32), (sx * 0.905, wy, 0.32)], 0.32, dim, res=40))
            parts.append(mesh("glass", [(sx * 0.803, -0.70, 0.95), (sx * 0.803, 1.25, 0.95), (sx * 0.70, 0.80, 1.33), (sx * 0.70, -0.25, 1.33)], [(0, 1, 2, 3)], dim))
        e = link(bpy.data.objects.new("car", None))
        for o in parts:
            o.parent = e; add(o)
        e.location, e.rotation_euler = (x, y, 0), (0, 0, turn)

    def table(x, y, r=0.55, seats=4, high=0.74):
        add(lathe("table", [(0, high), (r, high), (r, high - 0.035), (0.05, high - 0.05), (0.04, 0.05), (r * 0.5, 0.03), (r * 0.5, 0), (0, 0)], clay, (x, y, 0), 48))
        for i in range(seats):
            a = math.tau * (i + 0.35) / seats
            sx, sy = x + math.cos(a) * (r + 0.32), y + math.sin(a) * (r + 0.32)
            add(box("seat", (sx, sy, 0.44), (0.42, 0.42, 0.05), clay, 0.015, (0, 0, a)))
            add(box("rest", (sx + math.cos(a) * 0.2, sy + math.sin(a) * 0.2, 0.68), (0.04, 0.42, 0.46), clay, 0.015, (0, 0, a)))
            for lx in (-1, 1):
                for ly in (-1, 1):
                    px_, py_ = lx * 0.18, ly * 0.18
                    add(tube("leg", [(sx + px_ * math.cos(a) - py_ * math.sin(a), sy + px_ * math.sin(a) + py_ * math.cos(a), z) for z in (0, 0.43)], 0.014, clay))

    def window(x, y, z, w, h, along="x"):
        size = (w, 0.05, h) if along == "x" else (0.05, w, h)
        add(box("window", (x, y, z), size, dim))
        for i in (-1, 1):
            add(box("jamb", (x + (i * w / 2 if along == "x" else 0), y + (0 if along == "x" else i * w / 2), z), (0.07, 0.10, h + 0.1) if along == "x" else (0.10, 0.07, h + 0.1), clay, 0.01))
            add(box("sill", (x, y, z + i * h / 2), (w + 0.1, 0.10, 0.07) if along == "x" else (0.10, w + 0.1, 0.07), clay, 0.01))
        add(box("bar", (x, y, z), (0.04, 0.08, h) if along == "x" else (0.08, 0.04, h), clay))

    scene = what
    if scene in ("yard", "room"):
        slab(lawn if scene == "yard" else clay)
    if scene == "yard":
        for i in range(52):  # a fence along the back
            add(box("plank", (X0 + 0.18 + i * 0.228, Y1 - 0.18, 0.88), (0.19, 0.04, 1.76), clay, 0.008))
        add(box("rail", (0, Y1 - 0.13, 1.78), (11.8, 0.12, 0.06), clay))
        # the back of a house on the left
        add(box("house", (X0 + 0.55, 0.9, 1.55), (1.0, 6.4, 3.1), clay, 0.02)); add(box("eave", (X0 + 0.6, 0.9, 3.16), (1.36, 6.8, 0.14), clay, 0.02))
        window(X0 + 1.07, -0.9, 1.15, 1.9, 2.1, "y"); window(X0 + 1.07, 2.6, 1.6, 1.2, 1.1, "y")
        add(box("step", (X0 + 1.4, -0.9, 0.09), (0.7, 2.4, 0.18), clay, 0.02))
        tree(5.0, 5.2, 4.0, 3); tree(-3.6, 5.5, 4.4, 8)
        table(-2.9, -2.9); person(1.5, -2.2); person(2.2, -2.55, 1.62); person(3.2, -3.4, 1.2)
        for i in range(5):
            add(lathe("stone", [(0, 0.03), (0.3, 0.03), (0.32, 0.0)], clay, (-4.1 + i * 0.85, -1.35 - 0.1 * (i % 2), 0), 24))
    if scene == "drive":
        slab(lawn)
        add(box("drive", (0.7, cy - 0.5, 0.004), (9.2, Y1 - Y0 - 1.0, 0.03), road, 0.005))
        for i in range(1, 4):
            add(box("joint", (0.7, Y0 + i * 2.5, 0.021), (9.2, 0.03, 0.004), dim))
        add(box("house", (0, Y1 - 0.45, 1.75), (11.8, 0.8, 3.5), clay, 0.02)); add(box("eave", (0, Y1 - 0.5, 3.58), (12.0, 1.1, 0.16), clay, 0.02))
        window(-4.6, Y1 - 0.87, 1.7, 1.3, 1.2)
        for i in range(5):
            add(box("garage", (4.55, Y1 - 0.87, 0.28 + i * 0.5), (2.4, 0.05, 0.47), clay, 0.012))
        car(-4.35, -1.0, 0.0)
        for i in range(9):
            add(ball("hedge", (X1 - 0.45, -3.6 + i * 0.95, 0.38), 0.52, clay, 32))
        add(tube("post", [(4.6, -3.6, 0), (4.6, -3.6, 1.1)], 0.045, clay)); add(box("letters", (4.6, -3.6, 1.2), (0.24, 0.46, 0.24), clay, 0.05))
        person(0.6, -2.4); person(1.3, -2.8, 1.62)
    if scene == "hall":
        slab(clay)
        for i in range(1, 12):
            add(box("board", (X0 + i, cy, 0.002), (0.012, Y1 - Y0, 0.004), dim))
        add(box("wall", (0, Y1 - 0.1, 2.1), (12, 0.2, 4.2), clay, 0.01)); add(box("wall", (X0 + 0.1, cy, 2.1), (0.2, Y1 - Y0, 4.2), clay, 0.01))
        for y in (-2.9, -0.4, 2.1, 4.6):
            window(X0 + 0.21, y, 2.0, 1.25, 2.9, "y")
        for x in (-4.6, 4.6):
            window(x, Y1 - 0.21, 2.0, 1.25, 2.9)
        table(-3.6, -2.7, 0.75, 6); table(3.7, -3.0, 0.75, 6)
        person(0.4, -2.3); person(1.1, -2.7, 1.62); person(-0.7, -3.3, 1.78)
    if scene == "lot":
        slab(road)
        paint = mat("paint", (0.9, 0.9, 0.89), 0.8)
        for i in range(5):
            add(box("bay", (-5.6 + i * 2.8, -3.0, 0.004), (0.10, 2.7, 0.01), paint))
        add(box("shop", (0, Y1 - 0.45, 2.0), (11.8, 0.8, 4.0), clay, 0.02)); add(box("shelf", (0, Y1 - 0.95, 2.95), (11.8, 0.5, 0.1), clay, 0.02))
        window(-4.6, Y1 - 0.87, 1.4, 1.9, 1.9); window(4.6, Y1 - 0.87, 1.4, 1.9, 1.9)
        car(-4.2, -2.35, 0.0); car(4.25, -2.35, 0.0)
        for x, y in ((-4.4, 1.2), (-4.5, 3.2)):
            add(lathe("keg", [(0, 1.05), (0.42, 1.05), (0.42, 1.0), (0.27, 0.99), (0.31, 0.5), (0.27, 0.0), (0, 0)], clay, (x, y, 0), 40))
        person(-3.85, 1.0); person(-4.1, 2.3, 1.66); person(0.3, -2.0); person(1.0, -2.4, 1.62)
    under = box("under", (0, 0, -0.34), (60, 60, 0.02), clay)
    under.is_shadow_catcher = True
    s.render.film_transparent = True
    if scene == "room":
        for o in place + [under]:
            o.visible_camera = False
    else:
        for o in ROOM:
            o.is_holdout = True
    background((0.93, 0.95, 1.0), 0.75)
    light("SUN", (0, 0, 20), 3.1, (1, 0.965, 0.91), 0.06, (9.0, 11.5, 3.0)).rotation_euler = (math.radians(47), 0, math.radians(-38))
    a, up = math.radians(33), math.radians(29)
    aim, far = Vector((0.15, cy - 0.15, 0.95)), 60
    pos = aim + Vector((math.sin(a) * math.cos(up), -math.cos(a) * math.cos(up), math.sin(up))) * far
    cam = camera(tuple(pos), tuple(aim), 50)
    cam.data.type, cam.data.ortho_scale = "ORTHO", 17.0
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.color_mode = "RGBA"
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, round(px * 0.80), 100
    s.cycles.samples, s.render.image_settings.file_format, s.render.filepath = spp, "PNG", out
    s.view_settings.exposure = 0.0
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view

    q = lambda *p: [round(v, 4) for v in ((lambda c: (c.x, 1 - c.y))(world_to_camera_view(s, cam, Vector(p))))]
    json.dump({"width": [q(-W / 2, -1.15, 0), q(W / 2, -1.15, 0)], "depth": [q(W / 2 + 0.75, 0, 0), q(W / 2 + 0.75, D, 0)], "height": [q(-W / 2 - 0.35, 0, 0), q(-W / 2 - 0.35, 0, H)]}, open(os.path.dirname(out) + "/fit.json", "w"))
    bpy.ops.render.render(write_still=True)
