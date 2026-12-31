"""
Pictures of the tent. blender -b -P tent.py -- <view> <mode> <shape> <scale %> <samples> <out>
  view   outside | inside
  mode   outside: day | night | flat   inside: golf | cricket | hockey | soccer | club
  shape  wide | tall
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *  # noqa

view, mode, shape, scale, samples, out = sys.argv[-6:]
scale, samples = int(scale) / 100, int(samples)
s = reset()
rnd = random.Random(7)
NAME = "ROLL-IN"
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
W, D, HF, HB, R = 5.4, 5.2, 3.45, 3.05, 0.21  # width, depth, height at the front and back, tube radius
club = mode in ("night", "club")

# ── materials ──
pvc = mat("pvc", (0.012, 0.012, 0.013), 0.36)
t, n, l, bsdf = nodes(pvc)
co = n.new("ShaderNodeTexCoord")
no = n.new("ShaderNodeTexNoise")
no.inputs["Scale"].default_value = 3.2
no.inputs["Detail"].default_value = 5
no.inputs["Distortion"].default_value = 2.2
bp = n.new("ShaderNodeBump")
bp.inputs["Strength"].default_value = 0.35
bp.inputs["Distance"].default_value = 0.06
l.new(co.outputs["Object"], no.inputs["Vector"])
l.new(no.outputs[0], bp.inputs["Height"])
l.new(bp.outputs[0], bsdf.inputs["Normal"])
tubes = mat("tube", (0.014, 0.014, 0.015), 0.3, coat=0.15)
white = mat("white", (0.9, 0.9, 0.9), 0.5, emit=(1, 1, 1), strength=1.1 if club else 0.0)


def wrinkle(seed, amp, bulge):
    def f(u, v):
        p = Vector((u * 5 + seed, v * 4, seed * 1.7))
        k = noise.noise(p * 1.1) * 0.6 + abs(noise.noise(p * 2.6 + Vector((3, 1, 2)))) * 0.7 + abs(noise.noise(p * 6)) * 0.25
        edge = min(1, 9 * min(u, 1 - u, v, 1 - v))
        return amp * k * edge + bulge * math.sin(math.pi * u) * math.sin(math.pi * v)

    return f


# ── the frame: slightly wider at the feet, front arch higher than the back ──
tw = W / 2 - 0.22
FL, FR = (-W / 2, 0, R), (W / 2, 0, R)
FLt, FRt = (-tw, 0.25, HF - R), (tw, 0.25, HF - R)
BL, BR = (-W / 2, D, R), (W / 2, D, R)
BLt, BRt = (-tw, D, HB - R), (tw, D, HB - R)
for a, b in ((FL, FLt), (FR, FRt), (FLt, FRt), (BL, BLt), (BR, BRt), (BLt, BRt), (FLt, BLt), (FRt, BRt), (FL, BL), (FR, BR), (BL, BR)):
    tube("frame", [a, b], R, tubes)
for p in (FL, FR, FLt, FRt, BL, BR, BLt, BRt):
    ball("joint", p, R * 1.03, tubes)
mid = [tuple((Vector(a) + Vector(b)) / 2) for a, b in ((FL, BL), (FLt, BLt), (FR, BR), (FRt, BRt))]
tube("rib", mid[:2], R * 0.8, tubes)
tube("rib", mid[2:], R * 0.8, tubes)

grid("left", [FL, BL, BLt, FLt], 110, 70, pvc, wrinkle(1, 0.07, -0.05))
grid("right", [FR, BR, BRt, FRt], 110, 70, pvc, wrinkle(5, 0.07, 0.05))
grid("roof", [FLt, FRt, BRt, BLt], 100, 100, pvc, wrinkle(9, 0.05, 0.05))
grid("back", [BL, BR, BRt, BLt], 100, 60, pvc, wrinkle(13, 0.06, 0.0))
# the sign over the opening
top, low = HF - R * 0.6, HF - 0.98
grid("sign", [(-tw + 0.02, 0.02, low), (tw - 0.02, 0.02, low), (tw - 0.02, 0.05, top), (-tw + 0.02, 0.05, top)], 140, 30, pvc, wrinkle(17, 0.035, -0.02))
c = bpy.data.curves.new("name", "FONT")
c.body = NAME
c.font = bpy.data.fonts.load(FONT)
c.size = 0.56
c.align_x, c.align_y = "CENTER", "CENTER"
c.extrude = 0.004
o = link(bpy.data.objects.new("name", c))
o.location = (0, -0.045, (top + low) / 2 - 0.01)
o.rotation_euler = (math.pi / 2, 0, 0)
c.materials.append(white)
if view == "inside":  # the camera stands in the doorway, under the sign
    for q in (o, bpy.data.objects["sign"]):
        q.hide_render = True

# ── inside: floor, screen, lights ──
floor = mat("floor", (0.018, 0.018, 0.02), 0.32)
box("floor", (0, D / 2 + 0.05, 0.012), (W - 0.3, D - 0.2, 0.024), floor)
SW, SH, SZ = 4.44, 2.4975, 0.3
sy = D - 0.36
pic = mat("screen", (0, 0, 0), 0.7)
t, n, l, bsdf = nodes(pic)
im = n.new("ShaderNodeTexImage")
im.image = bpy.data.images.load(f"{HERE}/screens/{mode if view == 'inside' else ('club' if club else 'golf')}.png")
im.extension = "EXTEND"
hs = n.new("ShaderNodeHueSaturation")
hs.inputs["Saturation"].default_value = 1.18
l.new(im.outputs[0], hs.inputs["Color"])
l.new(hs.outputs[0], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = (1.5 if club else 1.15) if view == "inside" else (2.4 if club else 2.0)
grid("screen", [(-SW / 2, sy, SZ), (SW / 2, sy, SZ), (SW / 2, sy, SZ + SH), (-SW / 2, sy, SZ + SH)], 8, 4, pic)
rim = mat("rim", (0.01, 0.01, 0.01), 0.6)
for x in (-1, 1):
    box("rim", (x * (SW / 2 + 0.03), sy, SZ + SH / 2), (0.06, 0.05, SH + 0.12), rim)
for z in (SZ - 0.03, SZ + SH + 0.03):
    box("rim", (0, sy, z), (SW + 0.12, 0.05, 0.06), rim)

PINK, BLUE, AMBER = (1, 0.03, 0.42), (0.06, 0.16, 1), (1, 0.42, 0.08)
if club:
    for x, col in ((-1, PINK), (1, BLUE)):
        led = mat("led", (0, 0, 0), emit=col, strength=26)
        a, b = Vector(FLt if x < 0 else FRt), Vector(BLt if x < 0 else BRt)
        k = Vector((-x * 0.24, 0, -0.18))
        tube("led", [a + k, b + k], 0.014, led)
        a, b = Vector(FL if x < 0 else FR), Vector(BL if x < 0 else BR)
        k = Vector((-x * 0.24, 0, 0.0))
        tube("led", [a + k, b + k], 0.012, led)
    can = mat("can", (0.01, 0.01, 0.01), 0.4)
    for i, (x, y, col, tx, ty) in enumerate(((-1.7, 3.9, PINK, -0.5, 1.2), (-0.6, 4.1, BLUE, -1.9, 0.6), (0.6, 4.1, PINK, 1.9, 0.5), (1.7, 3.9, BLUE, 0.5, 1.1), (0, 2.4, AMBER, 0, 0.3))):
        z = 2.72
        light("SPOT", (x, y, z), 900 if view == "outside" else 620, col, 0.03, (tx, ty, 0), 0.34, 0.25)
        ball("can", (x, y, z + 0.09), 0.09, can, 20)
    vol = bpy.data.materials.new("haze")
    vol.use_nodes = True
    vt = vol.node_tree
    vt.nodes.remove(vt.nodes["Principled BSDF"])
    vs = vt.nodes.new("ShaderNodeVolumeScatter")
    vs.inputs["Density"].default_value = 0.085
    vs.inputs["Anisotropy"].default_value = 0.35
    vt.links.new(vs.outputs[0], vt.nodes["Material Output"].inputs["Volume"])
    box("haze", (0, D / 2 + 0.05, HB / 2 + 0.03), (W - 0.75, D - 0.9, HB - 0.45), vol)
    # mirror ball: a sphere of flat little mirrors
    mir = mat("mirror", (0.9, 0.9, 0.95), 0.04, 1.0)
    b = ball("mirrorball", (0, 2.15, 2.5), 0.24, mir, 34)
    for p in b.data.polygons:
        p.use_smooth = False
    tube("cord", [(0, 2.15, 2.7), (0, 2.15, 3.1)], 0.008, can)
    spk = mat("spk", (0.012, 0.012, 0.012), 0.5)
    cone = mat("cone", (0.03, 0.03, 0.032), 0.35)
    for x in (-2.16, 2.16):
        box("speaker", (x, 1.5, 0.52), (0.46, 0.42, 1.0), spk, 0.03)
        for z, r in ((0.36, 0.16), (0.78, 0.1)):
            q = ball("cone", (x, 1.285, z), r, cone, 32)
            q.scale = (1, 0.25, 1)

# ── props, near the camera ──
if view == "inside":
    box("ground", (0, -4, -0.012), (30, 8.2, 0.02), mat("dark ground", (0.014, 0.014, 0.015), 0.8))
    turf = mat("mat", (0.02, 0.022, 0.02), 0.95)
    if mode == "golf":
        box("mat", (0.55, 0.55, 0.04), (1.5, 1.5, 0.05), turf, 0.02)
        tube("tee", [(0.55, 0.3, 0.06), (0.55, 0.3, 0.115)], 0.012, mat("tee", (0.9, 0.12, 0.05), 0.4))
        g = mat("golfball", (0.93, 0.93, 0.92), 0.28, coat=0.5)
        t, n, l, bsdf = nodes(g)
        co = n.new("ShaderNodeTexCoord")
        v = n.new("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 62
        v.inputs["Randomness"].default_value = 0.25
        bp = n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.6
        bp.inputs["Distance"].default_value = 0.006
        l.new(co.outputs["Object"], v.inputs["Vector"])
        l.new(v.outputs["Distance"], bp.inputs["Height"])
        l.new(bp.outputs[0], bsdf.inputs["Normal"])
        ball("golfball", (0.55, 0.3, 0.19), 0.075, g, 96)
        focus = (0.55, 0.3, 0.19)
    if mode == "cricket":
        wood = mat("willow", (0.72, 0.5, 0.27), 0.42, coat=0.2)
        t, n, l, bsdf = nodes(wood)
        co = n.new("ShaderNodeTexCoord")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (34, 34, 1.2)
        no = n.new("ShaderNodeTexNoise")
        r = n.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (0.50, 0.30, 0.13, 1)
        r.color_ramp.elements[1].color = (0.80, 0.58, 0.33, 1)
        l.new(co.outputs["Object"], mp.inputs[0])
        l.new(mp.outputs[0], no.inputs["Vector"])
        l.new(no.outputs[0], r.inputs[0])
        l.new(r.outputs[0], bsdf.inputs["Base Color"])
        e = bpy.data.objects.new("bat", None)
        link(e)
        blade = box("blade", (0, 0, 0.36), (0.135, 0.05, 0.64), wood, 0.02)
        grip = tube("grip", [(0, 0, 0.66), (0, 0, 1.0)], 0.02, mat("grip", (0.015, 0.015, 0.016), 0.8))
        for q in (blade, grip):
            q.parent = e
        e.location = (0.98, 0.72, 0.03)
        e.rotation_euler = (0.1, 0.32, 0.35)
        red = mat("leather", (0.42, 0.012, 0.012), 0.28, coat=0.5)
        ball("cricketball", (0.42, 0.35, 0.115), 0.09, red, 64)
        seam = mat("seam", (0.9, 0.85, 0.75), 0.6)
        for k in (-0.012, 0, 0.012):
            q = tube("seam", [(math.cos(a) * 0.0905, k, math.sin(a) * 0.0905) for a in [math.tau * i / 60 for i in range(60)]], 0.0022, seam, True)
            q.location = (0.42, 0.35, 0.115)
            q.rotation_euler = (0.4, 0.2, 0.9)
        focus = (0.42, 0.3, 0.12)
    if mode == "hockey":
        puck = mat("puck", (0.012, 0.012, 0.012), 0.45)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.065, location=(0.3, 0.32, 0.057), vertices=64)
        q = bpy.context.object
        q.data.materials.append(puck)
        q.modifiers.new("b", "BEVEL").width = 0.008
        shaft = mat("shaft", (0.02, 0.02, 0.022), 0.3, coat=0.5)
        tape = mat("tape", (0.88, 0.88, 0.86), 0.8)
        tube("stick", [(1.62, 0.5, 1.75), (0.80, 0.42, 0.1)], 0.021, shaft)
        pts = [(0.80 - 0.36 * i / 10, 0.42 - 0.05 * math.sin(i / 10 * 2), 0) for i in range(11)]
        vs2 = [q2 for i, (x, y, _) in enumerate(pts) for q2 in ((x, y - 0.012, 0.03), (x, y - 0.012, 0.125), (x, y + 0.012, 0.125), (x, y + 0.012, 0.03))]
        fs2 = [(4 * i + a, 4 * i + 4 + a, 4 * i + 4 + (a + 1) % 4, 4 * i + (a + 1) % 4) for i in range(10) for a in range(4)] + [(0, 1, 2, 3), (40, 41, 42, 43)]
        mesh("blade", vs2, fs2, tape)
        focus = (0.4, 0.3, 0.08)
    if mode == "soccer":
        # a football: a cut-cornered icosahedron blown up to a sphere, five-sided panels black
        import bmesh

        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
        bmesh.ops.bevel(bm, geom=list(bm.verts), offset=100 / 3, offset_type="PERCENT", affect="VERTICES", segments=1, profile=0.5)
        d = bpy.data.meshes.new("football")
        bm.to_mesh(d)
        d.materials.append(mat("panel", (0.92, 0.92, 0.9), 0.32, coat=0.4))
        d.materials.append(mat("dark", (0.012, 0.012, 0.014), 0.32, coat=0.4))
        fo = link(bpy.data.objects.new("football", d))
        for p in d.polygons:
            p.material_index = 1 if len(p.vertices) == 5 else 0
        bpy.context.view_layer.objects.active = fo
        fo.select_set(True)
        for kind in ("inset", "sub"):
            if kind == "inset":
                bpy.ops.object.mode_set(mode="EDIT")
                bpy.ops.mesh.select_all(action="SELECT")
                bpy.ops.mesh.inset(thickness=0.012, use_individual=True)
                bpy.ops.object.mode_set(mode="OBJECT")
            else:
                sm = fo.modifiers.new("s", "SUBSURF")
                sm.subdivision_type = "SIMPLE"
                sm.levels = sm.render_levels = 4
                ca = fo.modifiers.new("c", "CAST")
                ca.factor = 1
                ca.radius = 1
                ca.use_radius_as_size = True
        for p in d.polygons:
            p.use_smooth = True
        fo.scale = (0.17, 0.17, 0.17)
        fo.rotation_euler = (0.5, 0.35, 0.2)
        fo.location = (0.45, 0.35, 0.195)
        focus = (0.45, 0.2, 0.2)
    if mode == "club":
        metal = mat("mic", (0.75, 0.75, 0.78), 0.28, 1.0)
        dark = mat("stand", (0.02, 0.02, 0.02), 0.35, 0.6)
        tube("stand", [(0.62, 0.95, 0.03), (0.62, 0.95, 1.42)], 0.014, dark)
        q = ball("base", (0.62, 0.95, 0.03), 0.16, dark)
        q.scale = (1, 1, 0.12)
        tube("body", [(0.62, 1.02, 1.36), (0.60, 0.80, 1.50)], 0.022, dark)
        m2 = ball("head", (0.595, 0.765, 1.525), 0.046, metal, 40)
        focus = (0.6, 0.78, 1.52)
    if mode != "club":
        light("AREA", (0.2, 1.6, 2.75), 60, (1, 0.96, 0.9), 1.2, (0.45, 0.4, 0), glossy=False)
        light("AREA", (-1.6, -0.9, 2.2), 30, (1, 0.93, 0.85), 0.8, (0.5, 0.4, 0.1), glossy=False)
        background((0.02, 0.022, 0.03), 0.5)
    else:
        light("AREA", (-0.9, -0.6, 2.2), 16, PINK, 0.5, (0.6, 0.8, 1.5))
        light("AREA", (1.9, 0.0, 1.9), 14, (0.3, 0.45, 1), 0.4, (0.6, 0.8, 1.4))
        background((0.01, 0.008, 0.02), 0.5)
    low_cam = 0.52 if mode != "club" else 1.35
    if shape == "wide":
        camera((-0.2, -1.95, low_cam + 0.28), (0.1, 3, 0.8 if mode != "club" else 1.55), 27, focus, 5.6)
        size = (1920, 1080)
    else:
        camera((0.1, -2.15, low_cam + 0.12), (0.16, 3, 1.18 if mode != "club" else 1.55), 27, focus, 5.6)
        size = (1200, 1500)
    render(out, int(size[0] * scale), int(size[1] * scale), samples, "AgX - Medium High Contrast", 0.35)
else:
    # ── the garden ──
    earth = mat("earth", (0.035, 0.05, 0.015), 1)
    ground = grid("ground", [(-26, -13, 0), (26, -13, 0), (26, 30, 0), (-26, 30, 0)], 90, 90, earth, lambda u, v: 0.05 * noise.noise(Vector((u * 14, v * 14, 0))))
    gm = mat("blade", (0.07, 0.15, 0.022), 0.6)
    t, n, l, bsdf = nodes(gm)
    oi = n.new("ShaderNodeObjectInfo")
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (0.045, 0.12, 0.014, 1)
    r.color_ramp.elements[1].color = (0.20, 0.25, 0.05, 1)
    l.new(oi.outputs["Random"], r.inputs[0])
    l.new(r.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Subsurface Weight"].default_value = 0.0
    # tufts of grass, placed thicker near the camera
    tufts = []
    for k in range(6):
        vs2, fs2 = [], []
        for i in range(26):
            a, q = rnd.random() * 6.28, rnd.random() * 0.09
            x, y, h, w = math.cos(a) * q, math.sin(a) * q, rnd.uniform(0.035, 0.085), 0.0035
            dx, dy, a2 = rnd.uniform(-0.035, 0.035), rnd.uniform(-0.035, 0.035), rnd.random() * 3.14
            c2, s2 = math.cos(a2) * w, math.sin(a2) * w
            b0 = len(vs2)
            vs2 += [(x - c2, y - s2, 0), (x + c2, y + s2, 0), (x + dx * 0.4 + c2 * 0.7, y + dy * 0.4 + s2 * 0.7, h * 0.6), (x + dx * 0.4 - c2 * 0.7, y + dy * 0.4 - s2 * 0.7, h * 0.6), (x + dx, y + dy, h)]
            fs2 += [(b0, b0 + 1, b0 + 2, b0 + 3), (b0 + 3, b0 + 2, b0 + 4)]
        o = mesh(f"tuft{k}", vs2, fs2, gm)
        o.location = (0, -200, 0)
        tufts.append(o.data)
    count = int(52000 * min(1, 0.35 + scale))
    for i in range(count):
        y = -9.6 + (rnd.random() ** 2.0) * 26
        x = rnd.uniform(-1, 1) * (3.2 + (y + 9.6) * 0.95)
        if abs(x) < W / 2 - 0.05 and 0.1 < y < D + 0.1:
            continue
        o = link(bpy.data.objects.new("g", rnd.choice(tufts)))
        k = rnd.uniform(0.8, 1.35) * (1 + max(0, y) * 0.03)
        o.location = (x, y, 0.0)
        o.scale = (k * 1.25, k * 1.25, k)
        o.rotation_euler[2] = rnd.random() * 6.28
    if mode == "flat":  # nothing blown up yet: hide the tent and lay a crumpled sheet in its place
        for q in list(bpy.data.objects):
            if q.name.split(".")[0] in ("frame", "joint", "rib", "left", "right", "roof", "back", "sign", "name", "screen", "rim", "floor"):
                q.hide_render = True

        def crumple(u, v):
            p = Vector((u * 2.6, v * 3.4, 4))
            p += Vector((noise.noise(p * 1.3), noise.noise(p * 1.3 + Vector((5, 5, 5))), 0)) * 0.7
            folds = (1 - abs(noise.noise(p * 1.6)) * 2.6) ** 3 if abs(noise.noise(p * 1.6)) < 0.38 else 0  # long soft ridges
            e = min(1, 22 * min(u, 1 - u, v, 1 - v)) ** 0.6
            return e * (0.09 + 0.15 * folds + 0.09 * noise.noise(p * 0.7) + 0.012 * noise.noise(p * 9))

        grid("sheet", [(-W / 2, -0.1, 0.01), (W / 2, -0.1, 0.01), (W / 2, D, 0.01), (-W / 2, D, 0.01)], 260, 260, pvc, crumple)
    fence = mat("fence", (0.30, 0.30, 0.31) if club else (0.7, 0.7, 0.69), 0.7)
    for i in range(300):
        box("plank", (-30 + i * 0.2, 13.5, 0.8), (0.185, 0.03, 1.6), fence)
    box("rail", (0, 13.48, 1.64), (60, 0.09, 0.07), fence)
    firs = [conifer(f"fir{i}", 10, mat(f"f{i}", (0.012 + 0.008 * i, 0.045 + 0.012 * i, 0.016), 0.95), 20 + i) for i in range(4)]
    for o in firs:
        o.location = (0, -300, 0)
    for x, y, k in ((-13, 18, 1.25), (-9.6, 20, 1.55), (-6.6, 17.5, 1.02), (-3.4, 22, 1.35), (0.4, 21, 0.95), (3.6, 23, 1.3), (6.8, 18, 1.15), (10, 20.5, 1.65), (13.4, 18, 1.3), (-17, 21, 1.6), (17, 21, 1.5), (-1.6, 26, 1.7), (7.6, 27, 1.8), (-7.6, 27, 1.9)):
        o = link(bpy.data.objects.new("fir", rnd.choice(firs).data))
        o.location = (x, y, -0.2)
        o.scale = (k, k, k)
        o.rotation_euler[2] = rnd.random() * 6
    if club:
        sky_gradient((0.035, 0.03, 0.075), (0.003, 0.004, 0.014), 1, 0.45)
        light("AREA", (-9, -9, 8), 420, (0.45, 0.55, 1), 6, (0, 1, 1.5))
        light("AREA", (0, 1.2, 0.9), 300, PINK, 2.6, (-1.2, -6, 0), glossy=False)
        light("AREA", (0.8, 1.2, 1.4), 230, BLUE, 2.0, (2.6, -6, 0), glossy=False)
        light("AREA", (6, 10, 7), 600, (0.4, 0.5, 1), 3, (0, 2.6, 2.6))
        bulbs = mat("bulb", (1, 0.8, 0.5), emit=(1, 0.62, 0.25), strength=30)
        for (x0, y0, z0), (x1, y1, z1) in (((-9, 12.8, 3.4), (-2.6, 1.0, 3.55)), ((2.6, 1.0, 3.55), (9.5, 5.5, 3.6))):
            pts = [(x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24, z0 + (z1 - z0) * i / 24 - 0.75 * math.sin(math.pi * i / 24)) for i in range(25)]
            tube("wire", pts, 0.008, rim)
            for p in pts[1:-1]:
                ball("bulb", (p[0], p[1], p[2] - 0.06), 0.035, bulbs, 12)
        exposure = 0.75
    else:
        sky_gradient((0.80, 0.56, 0.40), (0.035, 0.17, 0.62), 1.0, 0.4)
        light("SUN", (0, 0, 20), 5.2, (1, 0.70, 0.42), 0.02, (7, 10, 14.5))
        exposure = 0.15
    if shape == "wide":
        camera((-2.9, -8.6, 1.35), (-0.75, 1.5, 1.62), 32, (0, 0, 1.7), 0.9)
        size = (1920, 1080)
    else:
        camera((-2.1, -11.2, 1.45), (0.1, 1.5, 2.3), 35, (0, 0, 1.7), 0.9)
        size = (1080, 1920)
    render(out, int(size[0] * scale), int(size[1] * scale), samples, "AgX - Medium High Contrast", exposure)
