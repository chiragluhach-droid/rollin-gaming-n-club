"""Shared helpers for the tent pictures. Run inside Blender 5 (see render.sh)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "METAL"
    s.cycles.device = "GPU"
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.view_settings.view_transform = "AgX"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    return s


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, strength=1.0, coat=0.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def nodes(m):
    t = m.node_tree
    return t, t.nodes, t.links, t.nodes["Principled BSDF"]


def mesh(name, verts, faces, m=None, smooth=False):
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    if smooth:
        for p in d.polygons:
            p.use_smooth = True
    o = link(bpy.data.objects.new(name, d))
    if m:
        d.materials.append(m)
    return o


def grid(name, corners, nx, ny, m=None, fn=None, uv=True):
    """A grid stretched over four corners (a b c d, going round), moved point by point by fn(u, v) -> offset along the normal."""
    a, b, c, d = map(Vector, corners)
    n = (b - a).cross(d - a).normalized()
    vs, fs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
            vs.append(p + n * (fn(u, v) if fn else 0))
    for j in range(ny):
        for i in range(nx):
            k = j * (nx + 1) + i
            fs.append((k, k + 1, k + nx + 2, k + nx + 1))
    o = mesh(name, vs, fs, m, True)
    if uv:
        l = o.data.uv_layers.new()
        for p in o.data.polygons:
            for li in p.loop_indices:
                vi = o.data.loops[li].vertex_index
                l.data[li].uv = ((vi % (nx + 1)) / nx, (vi // (nx + 1)) / ny)
    return o


def tube(name, pts, r, m, cyclic=False, res=24):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = res // 4
    c.use_fill_caps = True
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts):
        q.co = (*p, 1)
    s.use_cyclic_u = cyclic
    o = link(bpy.data.objects.new(name, c))
    c.materials.append(m)
    for sp in c.splines:
        sp.use_smooth = True
    return o


def ball(name, loc, r, m, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    d = bpy.data.meshes.new(name)
    bm.to_mesh(d)
    for p in d.polygons:
        p.use_smooth = True
    d.materials.append(m)
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    return o


def box(name, loc, size, m, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    d = bpy.data.meshes.new(name)
    bm.to_mesh(d)
    d.materials.append(m)
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = 4
        for p in d.polygons:
            p.use_smooth = True
    return o


def light(kind, loc, energy, color=(1, 1, 1), size=1.0, aim=None, spot=0.8, blend=0.4, glossy=True):
    l = bpy.data.lights.new("l", kind)
    l.energy = energy
    l.color = color
    if kind == "AREA":
        l.size = size
    if kind == "SPOT":
        l.spot_size = spot
        l.spot_blend = blend
        l.shadow_soft_size = size
    if kind == "SUN":
        l.angle = size
    o = link(bpy.data.objects.new("l", l))
    o.location = loc
    o.visible_camera = False
    o.visible_glossy = glossy
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def camera(loc, aim, lens, focus=None, fstop=None, shift_y=0.0):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    c.shift_y = shift_y
    c.clip_end = 5000
    o = link(bpy.data.objects.new("c", c))
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        c.dof.use_dof = True
        c.dof.focus_distance = (Vector(focus) - Vector(loc)).length
        c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o


def background(color, strength=1.0):
    b = bpy.context.scene.world.node_tree.nodes["Background"]
    b.inputs[0].default_value = (*color, 1)
    b.inputs[1].default_value = strength


def sky_gradient(low, high, strength=1.0, power=0.5):
    """A plain sky: `low` at the horizon, `high` overhead."""
    t = bpy.context.scene.world.node_tree
    n, l = t.nodes, t.links
    g = n.new("ShaderNodeTexCoord")
    s = n.new("ShaderNodeSeparateXYZ")
    r = n.new("ShaderNodeValToRGB")
    p = n.new("ShaderNodeMath")
    p.operation = "POWER"
    p.use_clamp = True
    p.inputs[1].default_value = power
    l.new(g.outputs["Generated"], s.inputs[0])
    l.new(s.outputs["Z"], p.inputs[0])
    l.new(p.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].color = (*low, 1)
    r.color_ramp.elements[1].color = (*high, 1)
    l.new(r.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = strength


def conifer(name, h, m, seed):
    """A fir tree out of ragged, drooping rings."""
    rnd = random.Random(seed)
    vs, fs = [], []
    rings = int(30 + h)
    for k in range(rings):
        t = k / rings
        z = h * (0.08 + 0.92 * t)
        r = h * 0.2 * (1 - t) ** 0.85 + 0.05
        n = 44
        top = len(vs)
        vs.append((0, 0, z + h * 0.09))
        for i in range(n):
            a = math.tau * i / n + rnd.random() * 0.2
            q = r * (0.45 + 0.75 * rnd.random()) if i % 2 else r * (0.25 + 0.3 * rnd.random())
            vs.append((math.cos(a) * q, math.sin(a) * q, z - q * (0.25 + 0.3 * rnd.random())))
        for i in range(n):
            fs.append((top, top + 1 + i, top + 1 + (i + 1) % n))
    o = mesh(name, vs, fs, m)
    return o


def render(path, w, h, samples, look="AgX - Medium High Contrast", exposure=0.0):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100
    s.cycles.samples = samples
    s.view_settings.look = look
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = "PNG" if path.endswith("png") else "JPEG"
    s.render.image_settings.quality = 95
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
