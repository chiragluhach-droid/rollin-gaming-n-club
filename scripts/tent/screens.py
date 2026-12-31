"""The game scenes shown on the tent's screen: golf, cricket, hockey, soccer. blender -b -P screens.py -- <game> <scale %> <samples>"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *  # noqa

game, scale, samples = sys.argv[-3], int(sys.argv[-2]) / 100, int(sys.argv[-1])
s = reset()
rnd = random.Random(4)


def striped_grass(a, b, width, axis="Y"):
    m = mat("grass", a, 0.9)
    t, n, l, bsdf = nodes(m)
    co = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    mod = n.new("ShaderNodeMath")
    mod.operation = "PINGPONG"
    mod.inputs[1].default_value = width
    gt = n.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = width / 2
    no = n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 9
    no.inputs["Detail"].default_value = 8
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*a, 1)
    mx.inputs[7].default_value = (*b, 1)
    m2 = n.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    m2.blend_type = "MULTIPLY"
    m2.inputs[0].default_value = 0.55
    l.new(co.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs[axis], mod.inputs[0])
    l.new(mod.outputs[0], gt.inputs[0])
    l.new(gt.outputs[0], mx.inputs[0])
    l.new(co.outputs["Object"], no.inputs["Vector"])
    l.new(mx.outputs[2], m2.inputs[6])
    l.new(no.outputs[0], m2.inputs[7])
    l.new(m2.outputs[2], bsdf.inputs["Base Color"])
    return m


def stands(r0, r1, z0, z1, a0, a1, tint, glow=1.0, sx=1.0, dots=760):
    """A bank of seats with a crowd of small coloured dots, some of them phone lights."""
    m = mat("crowd", (0.02, 0.02, 0.03), 0.9)
    t, n, l, bsdf = nodes(m)
    uv = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (dots, dots / 11, 1)
    v = n.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 1
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = 0.18
    r.color_ramp.elements[0].color = (1, 1, 1, 1)
    r.color_ramp.elements[1].position = 0.42
    r.color_ramp.elements[1].color = (0, 0, 0, 1)
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1
    hs = n.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 0.75
    tn = n.new("ShaderNodeMix")
    tn.data_type = "RGBA"
    tn.inputs[0].default_value = 0.45
    tn.inputs[7].default_value = (*tint, 1)
    l.new(uv.outputs["UV"], mp.inputs[0])
    l.new(mp.outputs[0], v.inputs["Vector"])
    l.new(v.outputs["Distance"], r.inputs[0])
    l.new(v.outputs["Color"], hs.inputs["Color"])
    l.new(hs.outputs[0], tn.inputs[6])
    l.new(tn.outputs[2], mx.inputs[6])
    l.new(r.outputs[0], mx.inputs[7])
    l.new(mx.outputs[2], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = glow
    N, vs, fs = 120, [], []
    for i in range(N + 1):
        a = a0 + (a1 - a0) * i / N
        vs += [(math.cos(a) * r0 * sx, math.sin(a) * r0, z0), (math.cos(a) * r1 * sx, math.sin(a) * r1, z1)]
    for i in range(N):
        fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    o = mesh("stand", vs, fs, m)
    u = o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index
            u.data[li].uv = ((vi // 2) / N, vi % 2)
    return o


def flood(x, y, z, aim=(0, 0, 0), e=0):
    head = mat("lamp", (1, 1, 1), emit=(0.85, 0.93, 1), strength=70)
    pole = mat("pole", (0.1, 0.1, 0.12), 0.5)
    tube("p", [(x, y, 0), (x, y, z)], 0.35, pole)
    d = (Vector(aim) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler()
    for i in range(4):
        for j in range(3):
            o = box("h", (0, 0, 0), (1.1, 1.1, 0.2), head)
            o.rotation_euler = d
            o.location = Vector((x, y, z)) + d.to_matrix() @ Vector(((i - 1.5) * 1.6, (j - 1) * 1.6, 0))
    if e:
        light("SPOT", (x, y, z), e, (0.9, 0.95, 1), 1.5, aim, 1.2, 0.6)


def net(corners, nx, ny, r=0.006, sag=0.0):
    m = mat("net", (0.9, 0.9, 0.9), 0.7, emit=(1, 1, 1), strength=0.08)
    o = grid("net", corners, nx, ny, m, lambda u, v: sag * math.sin(math.pi * u) * math.sin(math.pi * v), uv=False)
    w = o.modifiers.new("w", "WIREFRAME")
    w.thickness = r * 2
    return o


if game == "golf":
    sky_gradient((1.0, 0.50, 0.20), (0.10, 0.30, 0.75), 0.95, 0.5)
    light("SUN", (0, 0, 50), 6.5, (1, 0.72, 0.42), 0.02, (70, 34, 34))

    def hill(x, y):
        z = 1.1 * math.sin(x * 0.035 + 1) * math.cos(y * 0.03) + 0.5 * math.sin(x * 0.09 + y * 0.05)
        z += max(0, (abs(x - 4 * math.sin(y * 0.02)) - 26)) * 0.09
        d = math.hypot((x - 3) / 15, (y - 118) / 11)
        z = z * min(1, d * 0.75) + 2.6 * math.exp(-(d**2) * 0.7)
        return z * min(1, max(0, (y + 2) / 16))

    N = 260
    vs = [((i / N - 0.5) * 300, j / N * 330 - 20, 0) for j in range(N + 1) for i in range(N + 1)]
    vs = [(x, y, hill(x, y)) for x, y, _ in vs]
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]
    m = striped_grass((0.16, 0.33, 0.045), (0.21, 0.40, 0.06), 9)
    t, n, l, bsdf = nodes(m)
    ground = mesh("ground", vs, fs, m, True)
    # sand, putting green and rough painted per point
    ca = ground.data.color_attributes.new("zone", "FLOAT_COLOR", "POINT")
    traps = [(-17, 108, 8, 4.4), (21, 104, 7, 4), (14, 132, 8, 3), (-9, 74, 6, 3.4)]
    for i, (x, y, z) in enumerate(vs):
        w = 0.12 * math.sin(x * 0.9) + 0.12 * math.sin(y * 0.7 + 2)
        sand = any(math.hypot((x - a) / c, (y - b) / d) + w < 1 for a, b, c, d in traps)
        green = math.hypot((x - 3) / 14, (y - 118) / 9.5) < 1
        rough = min(1, max(0, (abs(x - 4 * math.sin(y * 0.02)) - 21 + 3 * w) / 4))
        ca.data[i].color = (1.0 if sand else 0.0, 1.0 if green and not sand else 0.0, rough, 1)
    at = n.new("ShaderNodeAttribute")
    at.attribute_name = "zone"
    sp = n.new("ShaderNodeSeparateColor")
    l.new(at.outputs["Color"], sp.inputs[0])
    src = bsdf.inputs["Base Color"].links[0].from_socket
    for out, col in (("Blue", (0.055, 0.13, 0.022)), ("Green", (0.30, 0.56, 0.10)), ("Red", (0.86, 0.72, 0.48))):
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[7].default_value = (*col, 1)
        l.new(sp.outputs[out], mx.inputs[0])
        l.new(src, mx.inputs[6])
        src = mx.outputs[2]
    l.new(src, bsdf.inputs["Base Color"])
    fir = [conifer(f"fir{i}", 12, mat(f"f{i}", (0.018 + 0.01 * i, 0.055 + 0.012 * i, 0.02), 0.9), i) for i in range(4)]
    for o in fir:
        o.location = (0, -500, 0)
    for k in range(330):
        side = rnd.choice((-1, 1))
        y = rnd.uniform(24, 300)
        x = 4 * math.sin(y * 0.02) + side * (32 + rnd.random() ** 1.6 * 70)
        if y > 175:
            x = rnd.uniform(-120, 120)
        o = link(bpy.data.objects.new("t", rnd.choice(fir).data))
        k2 = rnd.uniform(0.7, 1.5)
        o.scale = (k2, k2, k2 * rnd.uniform(0.9, 1.3))
        o.rotation_euler[2] = rnd.random() * 6
        o.location = (x, y, hill(x, y) - 0.4)
    for row, (dist, h, col) in enumerate(((900, 190, (0.17, 0.25, 0.40)), (1500, 420, (0.36, 0.42, 0.58)))):
        ms = mat("mt", (0, 0, 0), 1, emit=col, strength=1.0)
        pts = [((i / 160 - 0.5) * 3600, dist, h * (0.35 + 0.35 * math.sin(i * 0.11 + row * 2) ** 2 + 0.18 * math.sin(i * 0.37 + row) + 0.09 * rnd.random())) for i in range(161)]
        vs2 = [p for q in pts for p in (q, (q[0], q[1], -20))]
        mesh("mt", vs2, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(160)], ms)
    z = hill(3, 118)
    tube("pin", [(3, 118, z), (3, 118, z + 6.2)], 0.09, mat("pin", (0.95, 0.95, 0.9), 0.4))
    f = grid("flag", [(3, 118, z + 4.4), (6.6, 118, z + 4.4), (6.6, 118, z + 6.2), (3, 118, z + 6.2)], 24, 4, mat("flag", (0.9, 0.05, 0.03), 0.6, emit=(0.9, 0.05, 0.03), strength=0.35), lambda u, v: 0.3 * u * math.sin(u * 7))
    camera((0, -1, 2.5), (1.5, 100, 3.8), 40)
    render(f"{HERE}/screens/golf.png", int(1600 * scale), int(900 * scale), samples, "AgX - High Contrast", 0.1)

if game == "cricket":
    sky_gradient((0.05, 0.07, 0.17), (0.004, 0.006, 0.02), 1)
    mesh("field", [(-120, -40, 0), (120, -40, 0), (120, 160, 0), (-120, 160, 0)], [(0, 1, 2, 3)], striped_grass((0.10, 0.27, 0.035), (0.15, 0.37, 0.05), 11))
    p = mat("pitch", (0.52, 0.38, 0.2), 0.9)
    mesh("pitch", [(-1.9, -3, 0.01), (1.9, -3, 0.01), (1.9, 24, 0.01), (-1.9, 24, 0.01)], [(0, 1, 2, 3)], p)
    w = mat("white", (0.95, 0.95, 0.95), 0.6, emit=(1, 1, 1), strength=0.35)
    for y in (4.2, 18.8):
        box("crease", (0, y, 0.015), (3.8, 0.09, 0.01), w)
    for i in (-1, 0, 1):
        tube("stump", [(i * 0.115, 20, 0), (i * 0.115, 20, 0.86)], 0.036, w)
    for i in (-0.5, 0.5):
        tube("bail", [(i * 0.115 - 0.055, 20, 0.88), (i * 0.115 + 0.055, 20, 0.88)], 0.02, mat("bail", (1, 0.2, 0.1), emit=(1, 0.15, 0.05), strength=6))
    rope = [(math.cos(a) * 74, 26 + math.sin(a) * 62, 0.25) for a in [math.tau * i / 120 for i in range(120)]]
    tube("rope", rope, 0.3, w, True)
    for r0, r1, z0, z1, c, g in ((84, 104, 1.5, 11, (0.1, 0.35, 1), 1.0), (107, 132, 15, 31, (0.9, 0.3, 0.15), 0.8)):
        o = stands(r0, r1, z0, z1, 0, math.tau, c, g)
        o.location = (0, 26, 0)
    adm = mat("ads", (0, 0, 0), emit=(0.25, 0.55, 1), strength=1.6)
    vs, fs = [], []
    for i in range(121):
        a = math.tau * i / 120
        vs += [(math.cos(a) * 82, 26 + math.sin(a) * 70, 0), (math.cos(a) * 82, 26 + math.sin(a) * 70, 1.5)]
    mesh("ads", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(120)], adm)
    for x, y in ((-92, 112), (92, 112), (-34, 158), (34, 158)):
        flood(x, y, 47 if abs(x) > 50 else 56, (0, 20, 0), 190000)
    light("SPOT", (-60, -40, 50), 190000, (0.95, 0.97, 1), 2, (0, 20, 0), 1.0)
    camera((0.35, -2.2, 1.6), (0, 24, 2.7), 30)
    render(f"{HERE}/screens/cricket.png", int(1600 * scale), int(900 * scale), samples, "AgX - High Contrast", 0.5)

if game == "hockey":
    background((0.01, 0.015, 0.03), 1)
    ice = mat("ice", (0.80, 0.9, 1), 0.12, coat=0.6)
    mesh("ice", [(-15, -20, 0), (15, -20, 0), (15, 12, 0), (-15, 12, 0)], [(0, 1, 2, 3)], ice)
    red = mat("red", (0.75, 0.02, 0.03), 0.35, emit=(0.8, 0.02, 0.03), strength=0.25, coat=0.6)
    box("line", (0, 0, 0.004), (30, 0.06, 0.004), red)
    crease = mat("crease", (0.18, 0.5, 0.95), 0.2)
    mesh("crease", [(0, 0, 0.003)] + [(math.cos(a) * 1.83, -math.sin(a) * 1.83, 0.003) for a in [math.pi * i / 40 for i in range(41)]], [(0, i + 1, i + 2) for i in range(40)], crease)
    tube("creaseline", [(math.cos(a) * 1.83, -math.sin(a) * 1.83, 0.004) for a in [math.pi * i / 40 for i in range(41)]], 0.025, red)
    for x in (-6.7, 6.7):
        tube("circle", [(x + math.cos(a) * 4.5, -6 + math.sin(a) * 4.5, 0.003) for a in [math.tau * i / 90 for i in range(90)]], 0.03, red, True)
    r = 0.045
    tube("goal", [(-0.915, 0, 0), (-0.915, 0, 1.22), (0.915, 0, 1.22), (0.915, 0, 0)], r, red)
    for p in ((-0.915, 0, 1.22), (0.915, 0, 1.22)):
        ball("j", p, r, red)
    tube("base", [(-0.915, 0, 0.03), (-0.75, 0.95, 0.03), (0.75, 0.95, 0.03), (0.915, 0, 0.03)], 0.03, red)
    net([(-0.915, 0, 1.2), (0.915, 0, 1.2), (0.8, 0.5, 1.15), (-0.8, 0.5, 1.15)], 26, 7)
    net([(-0.8, 0.5, 1.15), (0.8, 0.5, 1.15), (0.75, 0.95, 0), (-0.75, 0.95, 0)], 26, 18, sag=0.06)
    net([(-0.915, 0, 0), (-0.915, 0, 1.2), (-0.8, 0.5, 1.15), (-0.75, 0.95, 0)], 18, 9)
    net([(0.915, 0, 0), (0.915, 0, 1.2), (0.8, 0.5, 1.15), (0.75, 0.95, 0)], 18, 9)
    b = mat("boards", (0.93, 0.94, 0.96), 0.25, coat=0.5)
    y = mat("kick", (0.95, 0.68, 0.02), 0.3)
    arc = [(-13, -20)] + [(-5 + -8 * math.cos(a), -4 + 8 * math.sin(a)) for a in [math.pi / 2 * i / 24 for i in range(25)]] + [(5 + 8 * math.sin(a), -4 + 8 * math.cos(a)) for a in [math.pi / 2 * i / 24 for i in range(25)]] + [(13, -20)]

    def wall(z0, z1, m):
        vs = [q for x, yy in arc for q in ((x, yy, z0), (x, yy, z1))]
        return mesh("wall", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(arc) - 1)], m, True)

    wall(0, 0.2, y)
    wall(0.2, 1.07, b)
    tube("rail", [(x, yy, 1.09) for x, yy in arc], 0.04, mat("rail", (0.05, 0.2, 0.7), 0.4))
    o = stands(15, 34, 1.8, 13, 0, math.tau, (0.2, 0.35, 0.9), 0.9, dots=900)
    o.location = (0, -6, 0)
    for x in (-7, 0, 7):
        for yy in (-10, -2):
            light("AREA", (x, yy, 12), 430, (0.92, 0.96, 1), 2.4, (x * 0.4, yy + 2, 0))
    lamp = mat("lamp", (1, 1, 1), emit=(0.9, 0.95, 1), strength=26)
    for x in (-9, -3, 3, 9):
        box("lamp", (x, 16, 12.5), (3.2, 0.4, 0.6), lamp)
    camera((0.55, -6.6, 1.15), (0, 0, 1.12), 34)
    render(f"{HERE}/screens/hockey.png", int(1600 * scale), int(900 * scale), samples, "AgX - High Contrast", 0.1)

if game == "soccer":
    sky_gradient((0.42, 0.22, 0.32), (0.02, 0.035, 0.11), 1, 0.4)
    mesh("field", [(-70, -50, 0), (70, -50, 0), (70, 30, 0), (-70, 30, 0)], [(0, 1, 2, 3)], striped_grass((0.09, 0.25, 0.035), (0.14, 0.35, 0.05), 5.5))
    w = mat("white", (0.95, 0.95, 0.95), 0.5, emit=(1, 1, 1), strength=0.25)
    for loc, size in (((0, 0, 0.01), (60, 0.12, 0.01)), ((0, -5.5, 0.01), (18.3, 0.12, 0.01)), ((-9.15, -2.75, 0.01), (0.12, 5.5, 0.01)), ((9.15, -2.75, 0.01), (0.12, 5.5, 0.01))):
        box("line", loc, size, w)
    r = 0.075
    tube("goal", [(-3.66, 0, 0), (-3.66, 0, 2.44), (3.66, 0, 2.44), (3.66, 0, 0)], r, w)
    for p in ((-3.66, 0, 2.44), (3.66, 0, 2.44)):
        ball("j", p, r, w)
    net([(-3.66, 0, 2.44), (3.66, 0, 2.44), (3.66, 1.2, 2.4), (-3.66, 1.2, 2.4)], 60, 10, 0.009)
    net([(-3.66, 1.2, 2.4), (3.66, 1.2, 2.4), (3.66, 2.2, 0), (-3.66, 2.2, 0)], 60, 22, 0.009, 0.15)
    net([(-3.66, 0, 0), (-3.66, 0, 2.44), (-3.66, 1.2, 2.4), (-3.66, 2.2, 0)], 20, 14, 0.009)
    net([(3.66, 0, 0), (3.66, 0, 2.44), (3.66, 1.2, 2.4), (3.66, 2.2, 0)], 20, 14, 0.009)
    for r0, r1, z0, z1, c in ((30, 46, 1.6, 10, (1, 0.35, 0.1)), (48, 66, 13, 26, (0.95, 0.15, 0.2))):
        o = stands(r0, r1, z0, z1, 0.02, math.pi - 0.02, c, 0.9, 1.5)
        o.location = (0, -14, 0)
    ads = mat("ads", (0, 0, 0), emit=(1, 0.42, 0.1), strength=1.5)
    mesh("ads", [(-34, 7, 0), (34, 7, 0), (34, 7, 0.95), (-34, 7, 0.95)], [(0, 1, 2, 3)], ads)
    for x in (-40, 40):
        flood(x, 30, 32, (0, -5, 0), 62000)
    flood(-15, 48, 38)
    flood(15, 48, 38)
    light("SPOT", (24, -44, 28), 62000, (1, 0.93, 0.85), 2, (0, -3, 0), 0.9)
    camera((1.1, -12.4, 1.25), (0, 0, 2.15), 32)
    render(f"{HERE}/screens/soccer.png", int(1600 * scale), int(900 * scale), samples, "AgX - High Contrast", 0.35)
