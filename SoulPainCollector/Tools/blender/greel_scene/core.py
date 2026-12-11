"""Greel scene core: palette, materials, primitive builders, lights, render rig.

All geometry is generated with from_pydata so the script does not depend on
operator signatures. Units are metres, Z up. The level uses the concept-map
mapping from build_layout.py:

    P(px, py) = (-(px - 836) * 0.18, (py - 470) * 0.18)

so image left is +X, image down is +Y, and the camera sits on +Y.
"""

import math
import random
import random

import bpy
from mathutils import Euler, Matrix, Vector

# --------------------------------------------------------------------- constants

KIT_BLEND = (r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector"
             r"\SoulPainCollector\ArtSource\Greel\Greel_Level.blend")
ROOT = (r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector"
        r"\SoulPainCollector")
OUT_BLEND = ROOT + r"\ArtSource\Greel\Greel_Scene.blend"
RENDER_DIR = ROOT + r"\ArtSource\Greel\Renders"

SCALE_PX = 0.18
CX, CY = 800.0, 450.0

# Palette taken from the concept map.
BG = (0.020, 0.014, 0.038)
DIRT = "#4A3B3F"
DIRT_DARK = "#2C2430"
ROCK = "#3B3244"
ROCK_DARK = "#241E2E"
STONE = "#3A3640"
STONE_LIGHT = "#4E485A"
WOOD = "#6B4A32"
WOOD_DARK = "#3E2A1D"
METAL = "#5A5F66"
RUST = "#7A3E22"
AMBER = "#FFB347"
PINK = "#FF2E88"
CYAN = "#2EF2FF"
VIOLET = "#8A3CFF"
RUNE = "#FF1E3C"
ROSE = "#C0142C"
CREAM = "#E6D7B8"
TEAL = "#2E8FA0"

_rng = random.Random(7)


def P(px, py):
    return (-(px - CX) * SCALE_PX, (py - CY) * SCALE_PX)


def rnd(a=0.0, b=1.0):
    return _rng.uniform(a, b)


def hex_rgb(h, s=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r * s, g * s, b * s, 1.0)


# --------------------------------------------------------------------- scene I/O

def open_kit():
    bpy.ops.wm.open_mainfile(filepath=KIT_BLEND)
    for c in bpy.data.collections:
        c.hide_render = False
        c.hide_viewport = False
    return bpy.context.scene


def collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def clear_collection(name):
    col = bpy.data.collections.get(name)
    if col is not None:
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return collection(name)


def asset(name):
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise KeyError("missing kit asset " + name)
    return obj


def place(asset_name, col, loc, yaw=0.0, scale=1.0, name=None, tilt=0.0, parent=None):
    """Instance a kit asset's mesh data at a location (shared mesh, no copy)."""
    src = asset(asset_name)
    obj = bpy.data.objects.new(name or ("%s@%d_%d" % (asset_name, loc[0], loc[1])), src.data)
    obj.location = loc
    obj.rotation_euler = Euler((tilt, 0.0, math.radians(yaw)), 'XYZ')
    if isinstance(scale, (tuple, list)):
        obj.scale = scale
    else:
        obj.scale = (scale, scale, scale)
    col.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj


# --------------------------------------------------------------------- geometry

def _mesh(name, verts, faces, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    if smooth:
        for poly in me.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat if not isinstance(mat, str) else mats(mat))
    return obj


def _finish(obj, col, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, shade=None):
    obj.location = loc
    obj.rotation_euler = Euler(rot, 'XYZ')
    col.objects.link(obj)
    if bevel > 0:
        m = obj.modifiers.new("bevel", 'BEVEL')
        m.width = bevel
        m.segments = 2
        m.limit_method = 'ANGLE'
        m.angle_limit = math.radians(40)
        m.harden_normals = False
    if shade == 'smooth':
        for poly in obj.data.polygons:
            poly.use_smooth = True
    elif shade == 'auto':
        obj.data.shade_smooth()
        m = obj.modifiers.new("wn", 'WEIGHTED_NORMAL')
        m.keep_sharp = True
    return obj


def box(name, size, col, loc, rot=(0, 0, 0), mat=None, bevel=0.03, shade=None, uv=True):
    sx, sy, sz = (s * 0.5 for s in size)
    verts = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
             (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = _mesh(name, verts, faces, mat)
    obj["size"] = tuple(size)
    # keep pivot at the base so props sit on the ground
    obj.data.transform(Matrix.Translation((0, 0, sz)))
    return _finish(obj, col, loc, rot, bevel, shade)


def prism(name, r1, r2, h, segs, col, loc, rot=(0, 0, 0), mat=None, bevel=0.0,
          shade='smooth', cap=True):
    verts, faces = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts.append((math.cos(a) * r1, math.sin(a) * r1, 0.0))
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts.append((math.cos(a) * r2, math.sin(a) * r2, h))
    for i in range(segs):
        j = (i + 1) % segs
        faces.append((i, j, segs + j, segs + i))
    if cap:
        faces.append(tuple(range(segs - 1, -1, -1)))
        faces.append(tuple(range(segs, segs * 2)))
    obj = _mesh(name, verts, faces, mat)
    return _finish(obj, col, loc, rot, bevel, shade)


def sphere(name, r, col, loc, rot=(0, 0, 0), mat=None, segs=16, rings=10, scale=(1, 1, 1)):
    verts, faces = [], []
    for i in range(rings + 1):
        phi = math.pi * i / rings
        for j in range(segs):
            th = 2 * math.pi * j / segs
            verts.append((r * math.sin(phi) * math.cos(th) * scale[0],
                          r * math.sin(phi) * math.sin(th) * scale[1],
                          r * math.cos(phi) * scale[2]))
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    obj = _mesh(name, verts, faces, mat)
    return _finish(obj, col, loc, rot, 0.0, 'smooth')


def disc(name, r, segs, col, loc, rot=(0, 0, 0), mat=None, r_inner=0.0, z=0.0):
    verts, faces = [], []
    if r_inner <= 0:
        verts.append((0, 0, z))
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
        for i in range(segs):
            faces.append((0, 1 + i, 1 + (i + 1) % segs))
        faces = [f[::-1] for f in faces]
    else:
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((math.cos(a) * r_inner, math.sin(a) * r_inner, z))
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((i, j, segs + j, segs + i))
    obj = _mesh(name, verts, faces, mat)
    return _finish(obj, col, loc, rot, 0.0)


def torus(name, r, minor, segs, msegs, col, loc, rot=(0, 0, 0), mat=None, arc=1.0):
    verts, faces = [], []
    n = int(segs * arc)
    for i in range(n + 1):
        a = 2 * math.pi * arc * i / segs
        ca, sa = math.cos(a), math.sin(a)
        for j in range(msegs):
            b = 2 * math.pi * j / msegs
            verts.append(((r + minor * math.cos(b)) * ca,
                          (r + minor * math.cos(b)) * sa,
                          minor * math.sin(b)))
    for i in range(n):
        for j in range(msegs):
            a = i * msegs + j
            b = i * msegs + (j + 1) % msegs
            faces.append((a, b, b + msegs, a + msegs))
    obj = _mesh(name, verts, faces, mat)
    return _finish(obj, col, loc, rot, 0.0, 'smooth')


def quad(name, size, col, loc, rot=(0, 0, 0), mat=None):
    sx, sy = size[0] * 0.5, size[1] * 0.5
    obj = _mesh(name, [(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)],
                [(0, 1, 2, 3)], mat)
    return _finish(obj, col, loc, rot, 0.0)


def ribbon(name, pts, half_w, col, z=0.0, mat=None, crown=0.0, uv_scale=0.12,
           taper=None):
    """Sweep a flat strip through 2D points [(x, y), ...] laid on the ground."""
    verts, faces = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        if i < n - 1:
            dx, dy = pts[i + 1][0] - x, pts[i + 1][1] - y
        else:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = half_w * (taper(i / max(1, n - 1)) if taper else 1.0)
        verts.append((x + nx * w, y + ny * w, z + crown))
        verts.append((x - nx * w, y - ny * w, z + crown))
    for i in range(n - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    obj = _mesh(name, verts, faces, mat)
    uvl = obj.data.uv_layers.new(name="UVMap")
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            v = obj.data.vertices[obj.data.loops[li].vertex_index]
            uvl.data[li].uv = (v.co.x * uv_scale + 0.5, v.co.y * uv_scale + 0.5)
    return _finish(obj, col, (0, 0, 0))


def join(objs, name, col=None):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs,
                                   selected_objects=objs, object=objs[0]):
        bpy.ops.object.join()
    obj = objs[0]
    obj.name = name
    return obj


def merge_objects(name, col, objs, recentre=True):
    """Merge meshes (read-only from their current world matrix) into one object."""
    verts, faces, mats_out, face_mats = [], [], [], []
    slot_map = {}
    for o in objs:
        if o.type != 'MESH':
            continue
        me = o.data
        mw = o.matrix_world
        base = len(verts)
        for v in me.vertices:
            verts.append(tuple(mw @ v.co))
        local_slots = []
        for m in me.materials:
            key = m.name if m else "MISSING"
            if key not in slot_map:
                slot_map[key] = len(mats_out)
                mats_out.append(mats(key) if m else None)
            local_slots.append(slot_map[key])
        for p in me.polygons:
            faces.append(tuple(i + base for i in p.vertices))
            face_mats.append(local_slots[p.material_index] if local_slots else 0)
    new = bpy.data.meshes.new(name)
    new.from_pydata(verts, [], faces)
    new.validate()
    new.update()
    for m in mats_out:
        if m:
            new.materials.append(m)
    for i, p in enumerate(new.polygons):
        p.material_index = face_mats[i] if i < len(face_mats) else 0
    obj = bpy.data.objects.new(name, new)
    col.objects.link(obj)
    if recentre:
        lo = Vector((min(v[0] for v in verts), min(v[1] for v in verts),
                     min(v[2] for v in verts)))
        hi = Vector((max(v[0] for v in verts), max(v[1] for v in verts),
                     max(v[2] for v in verts)))
        centre = (lo + hi) * 0.5
        centre.z = lo.z
        new.transform(Matrix.Translation(-centre))
        obj["kit_centre"] = tuple(centre)
    return obj


def apply_mods(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    old = obj.data
    obj.modifiers.clear()
    obj.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return obj


# --------------------------------------------------------------------- materials

def _nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf, out


def _noise(nt, scale, detail=4.0, rough=0.5, coord='Object'):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(tc.outputs[coord], n.inputs["Vector"])
    return tc, n


def mat_flat(name, color, rough=0.8, metal=0.0, emit=None, strength=0.0, spec=0.4):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    bsdf.inputs["Base Color"].default_value = hex_rgb(color) if isinstance(color, str) else color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit:
        bsdf.inputs["Emission Color"].default_value = hex_rgb(emit) if isinstance(emit, str) else emit
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


def mat_noise(name, c1, c2, scale=4.0, rough=0.85, bump=0.25, detail=6.0, coord='Object'):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    tc, n = _noise(nt, scale, detail)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = hex_rgb(c1)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = hex_rgb(c2)
    nt.links.new(n.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if bump > 0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.12
        nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_stripes(name, c1, c2, axis='X', freq=1.6, rough=0.9):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = axis
    wave.inputs["Scale"].default_value = freq
    wave.inputs["Distortion"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_rgb(c1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = hex_rgb(c2)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def mat_ground(name="M_Ground_Dirt"):
    """Dirt with broad patches plus finer grit so the valley floor is not flat."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    coarse = nt.nodes.new("ShaderNodeTexNoise")
    coarse.inputs["Scale"].default_value = 0.055
    coarse.inputs["Detail"].default_value = 5.0
    coarse.inputs["Roughness"].default_value = 0.7
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 1.9
    fine.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = hex_rgb("#3E3550")
    ramp.color_ramp.elements[1].position = 0.70
    ramp.color_ramp.elements[1].color = hex_rgb("#877699")
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.35
    nt.links.new(tc.outputs["Object"], coarse.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    nt.links.new(coarse.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(fine.outputs["Fac"], mix.inputs[1])
    nt.links.new(ramp.outputs[0], mix.inputs[1])
    nt.links.new(fine.outputs["Fac"], mix.inputs[2])
    nt.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.5
    bmp.inputs["Distance"].default_value = 0.6
    nt.links.new(fine.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_planks(name, c1, c2, axis='X', freq=6.0):
    """Wood with plank seams plus grain."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = axis
    wave.inputs["Scale"].default_value = freq
    wave.inputs["Distortion"].default_value = 1.5
    wave.inputs["Detail"].default_value = 2.0
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 22.0
    n.inputs["Detail"].default_value = 6.0
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.55
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = hex_rgb(c1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = hex_rgb(c2)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[1])
    nt.links.new(n.outputs["Fac"], mix.inputs[2])
    nt.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_emit(name, color, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    col = hex_rgb(color) if isinstance(color, str) else color
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Emission Color"].default_value = col
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.35
    m.use_backface_culling = False
    return m


def mat_crystal(name, color, strength=4.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    col = hex_rgb(color) if isinstance(color, str) else color
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Emission Color"].default_value = col
    bsdf.inputs["Emission Strength"].default_value = strength
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.35
    bsdf.inputs["IOR"].default_value = 1.6
    return m


def mat_glow_decay(name, color, strength):
    """Emissive driven by a gradient so flames fade upward."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, bsdf, _ = _nodes(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_rgb(color)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    multi = nt.nodes.new("ShaderNodeMath")
    multi.operation = 'MULTIPLY'
    multi.inputs[1].default_value = strength
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Emission Color"])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    nt.links.new(ramp.outputs[0], bsdf.inputs["Emission Strength"])
    nt.links.new(ramp.outputs[0], multi.inputs[0])
    nt.links.new(multi.outputs[0], bsdf.inputs["Emission Strength"])
    return m


MATS = {}


def mats(name):
    return bpy.data.materials.get(name) or MATS.get(name)


def build_materials():
    """Upgrade the kit materials in place and add the scene-only ones."""
    MATS.update({
        "M_Wood_Weathered": mat_planks("M_Wood_Weathered", WOOD, "#4E3324", 'X', 3.2),
        "M_Wood_Dark": mat_planks("M_Wood_Dark", WOOD_DARK, "#25170F", 'X', 4.5),
        "M_Metal_Corrugated": mat_noise("M_Metal_Corrugated", METAL, "#7C828C", 2.5, 0.5, 0.08),
        "M_Metal_Rust": mat_noise("M_Metal_Rust", RUST, "#4A2415", 5.0, 0.8, 0.2),
        "M_Stone_Gothic": mat_noise("M_Stone_Gothic", "#3D3949", "#544E64", 1.6, 0.85, 0.35, 8.0),
        "M_Flagstone": mat_noise("M_Flagstone", "#3F3A50", "#5A5270", 2.2, 0.9, 0.3),
        "M_Dirt_Road": mat_noise("M_Dirt_Road", "#5C4C62", "#3A3048", 0.9, 0.95, 0.3, 8.0),
        "M_Asphalt": mat_noise("M_Asphalt", "#4E4758", "#302B38", 1.4, 0.92, 0.35, 8.0),
        "M_Ground_Dirt": mat_ground(),
        "M_Gravel_Shoulder": mat_noise("M_Gravel_Shoulder", "#62546E", "#372F42", 2.6, 0.97, 0.5, 6.0),
        "M_Rock": mat_noise("M_Rock", "#514769", "#312A40", 0.55, 0.88, 0.6, 8.0),
        "M_Rock_Cliff": mat_noise("M_Rock_Cliff", "#4A4062", "#2B2439", 0.8, 0.9, 0.7, 8.0),
        "M_Canvas_Stripe": mat_stripes("M_Canvas_Stripe", "#B8463C", CREAM, 'X', 1.4),
        "M_Canvas_Teal": mat_stripes("M_Canvas_Teal", TEAL, CREAM, 'X', 1.4),
        "M_Canvas_Cream": mat_flat("M_Canvas_Cream", CREAM, 0.92),
        "M_Rubber_Black": mat_flat("M_Rubber_Black", "#141016", 0.85),
        "M_Grass_Dead": mat_noise("M_Grass_Dead", "#5A4A34", "#2E2418", 12.0, 0.9, 0.0),
        "M_Sandbag": mat_noise("M_Sandbag", "#6B5B45", "#463A2C", 9.0, 0.94, 0.2),
        "M_Banner_Red": mat_flat("M_Banner_Red", "#8E1020", 0.9, 0.0, "#4A0810", 0.3),
        "M_Bone": mat_flat("M_Bone", "#C9BFA8", 0.7),
        "M_Window_Warm": mat_emit("M_Window_Warm", "#FFB25A", 2.6),
        "M_Window_Red": mat_emit("M_Window_Red", RUNE, 3.4),
        "M_Fire_Outer": mat_glow_decay("M_Fire_Outer", "#FF7A18", 9.0),
        "M_Fire_Inner": mat_glow_decay("M_Fire_Inner", "#FFD24A", 13.0),
        "M_Ember": mat_emit("M_Ember", "#FF9A3C", 6.0),
        "M_Holo_Panel": mat_glow_decay("M_Holo_Panel", "#B14BFF", 2.4),
    })
    # kit emissive materials keep their colour but get a scene-level punch
    for name, colour, strength in (
            ("M_Neon_Pink", PINK, 7.0),
            ("M_Neon_Cyan", CYAN, 7.0),
            ("M_Neon_Amber", AMBER, 5.5),
            ("M_Rune_Red", RUNE, 7.0),
            ("M_Glass_Rose", ROSE, 4.0)):
        mat_emit(name, colour, strength)
    mat_crystal("M_Crystal_Violet", VIOLET, 3.0)
    mat_crystal("M_Crystal_Cyan", CYAN, 3.0)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if m is None:
                    o.data.materials[i] = mats("M_Stone_Gothic")
    return MATS


class MeshBuilder:
    """Accumulate many boxes/cylinders into one mesh with per-piece materials."""

    def __init__(self, name, col, mat_names):
        self.name = name
        self.col = col
        self.verts = []
        self.faces = []
        self.mat_idx = []
        self.mats = []
        for m in mat_names:
            self.mats.append(mats(m))

    def _add(self, verts, faces, mat):
        base = len(self.verts)
        self.verts += verts
        self.faces += [tuple(i + base for i in f) for f in faces]
        self.mat_idx += [self.mats.index(mats(mat)) if mats(mat) in self.mats else 0] * len(faces)

    def box(self, size, loc, rot=(0, 0, 0), mat=0, pivot='center'):
        sx, sy, sz = (s * 0.5 for s in size)
        base = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
                (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        if pivot == 'bottom':
            base = [(x, y, z + sz) for (x, y, z) in base]
        M = Euler(rot, 'XYZ').to_matrix()
        v = [tuple((M @ Vector(p)) + Vector(loc)) for p in base]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                 (2, 3, 7, 6), (3, 0, 4, 7)]
        self._add(v, faces, mat if isinstance(mat, str) else self.mats[mat].name)

    def cyl(self, r1, r2, h, segs, loc, rot=(0, 0, 0), mat=0, cap=True):
        verts, faces = [], []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((math.cos(a) * r1, math.sin(a) * r1, 0.0))
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((math.cos(a) * r2, math.sin(a) * r2, h))
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((i, j, segs + j, segs + i))
        if cap:
            faces.append(tuple(range(segs - 1, -1, -1)))
            faces.append(tuple(range(segs, segs * 2)))
        M = Euler(rot, 'XYZ').to_matrix()
        v = [tuple((M @ Vector(p)) + Vector(loc)) for p in verts]
        self._add(v, faces, mat if isinstance(mat, str) else self.mats[mat].name)

    def quad(self, size, loc, rot=(0, 0, 0), mat=0):
        sx, sy = size[0] * 0.5, size[1] * 0.5
        M = Euler(rot, 'XYZ').to_matrix()
        v = [tuple((M @ Vector(p)) + Vector(loc))
             for p in [(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)]]
        self._add(v, [(0, 1, 2, 3)], mat if isinstance(mat, str) else self.mats[mat].name)

    def build(self, bevel=0.0, smooth=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.validate()
        me.update()
        for m in self.mats:
            me.materials.append(m)
        for i, p in enumerate(me.polygons):
            p.material_index = self.mat_idx[i] if i < len(self.mat_idx) else 0
            p.use_smooth = smooth
        obj = bpy.data.objects.new(self.name, me)
        self.col.objects.link(obj)
        if bevel > 0:
            m = obj.modifiers.new("bevel", 'BEVEL')
            m.width = bevel
            m.segments = 1
            m.limit_method = 'ANGLE'
            m.angle_limit = math.radians(40)
        return obj


def cable(col, p1, p2, sag=0.6, r=0.022, segs=10, mat="M_Rubber_Black", name="CABLE"):
    """Catenary of thin cylinders between two points."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    ln = d.length
    if ln < 1e-3:
        return None
    mid = (p1 + p2) * 0.5 - Vector((0, 0, sag))
    prev = p1
    obj = None
    for i in range(1, segs + 1):
        t = i / segs
        # quadratic bezier through the sagged mid point
        a = p1 * (1 - t) ** 2 + mid * 2 * (1 - t) * t + p2 * t * t
        seg = a - prev
        sl = seg.length
        if sl < 1e-4:
            continue
        verts = [(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0),
                 (sl - r, -r, 0), (sl + r, -r, 0), (sl + r, r, 0), (sl - r, r, 0)]
        faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.validate()
        me.materials.append(mats(mat))
        o = bpy.data.objects.new(name, me)
        o.location = prev
        q = seg.to_track_quat('X', 'Z')
        o.rotation_euler = q.to_euler()
        col.objects.link(o)
        prev = a
    return obj


def cables_along(col, points, z_at, sag=0.7):
    """String cables across successive points (used for overhead wires)."""
    out = []
    for i in range(len(points) - 1):
        out.append(cable(col, (points[i][0], points[i][1], z_at[i]),
                         (points[i + 1][0], points[i + 1][1], z_at[i + 1]),
                         sag=sag, name="WIRE_%d" % i))
    return out


# --------------------------------------------------------------------- lights

def point_light(col, name, loc, power=80.0, color=(1.0, 0.7, 0.4), radius=0.35,
                shadow=False, parent=None):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = power
    ld.color = color[:3]
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    if hasattr(ld, "use_soft_falloff"):
        ld.use_soft_falloff = True
    obj = bpy.data.objects.new(name, ld)
    obj.location = loc
    col.objects.link(obj)
    if parent:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def spot_light(col, name, loc, power, color, angle=45.0, blend=0.4, target=None,
               soft=0.3):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = power
    ld.color = color[:3]
    ld.spot_size = math.radians(angle)
    ld.spot_blend = blend
    ld.shadow_soft_size = soft
    ld.use_shadow = False
    obj = bpy.data.objects.new(name, ld)
    obj.location = loc
    col.objects.link(obj)
    if target is not None:
        d = Vector(target) - Vector(loc)
        obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return obj


def aim(obj, target):
    d = Vector(target) - Vector(obj.location)
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# --------------------------------------------------------------------- camera / render

def setup_world(strength=1.0, top="#241B45", bottom="#0A0814", mist=0.0016):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("GreelNight")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = hex_rgb(bottom)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = hex_rgb(top)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    if mist > 0:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Density"].default_value = mist
        vol.inputs["Anisotropy"].default_value = 0.4
        nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return world


# Post-processing stack. Every Greel view renders through it; the numbers are
# tuned against the 1600x900 hero shot and scale with frame size where needed.
POST = {
    "bloom_threshold": 1.35,
    "bloom_size": 0.6,
    "bloom_strength": 0.24,
    "shadow_lift": (0.003, 0.002, 0.007, 1.0),    # cool black point (ASC-CDL offset)
    "highlight_gain": (1.03, 1.02, 1.00, 1.0),    # warm highlights (ASC-CDL slope)
    "saturation": 1.07,
    "dispersion": 0.02,                           # chromatic aberration at frame edges
    "vignette": 0.45,                             # 0 = off, 1 = black corners
    "sharpen": 0.45,
    "grain": 0.07,
}


def _post_node(ng, *types):
    """First node type this Blender build actually has, else None."""
    for name in types:
        try:
            return ng.nodes.new(name)
        except Exception:
            continue
    return None


def _post_set(node, key, value):
    """Set an input by name, skipping sockets this build lacks. When several
    sockets share the name (Lift/Gamma/Gain are both VALUE and RGBA), pick the
    one whose type matches the value, so a tuple never lands in a float socket."""
    if node is None:
        return False
    if isinstance(value, (tuple, list)):
        want = 'RGBA' if len(value) == 4 else 'VECTOR'
    else:
        want = 'VALUE'
    matches = [s for s in node.inputs if s.name == key]
    matches.sort(key=lambda s: 0 if s.type == want else 1)
    for socket in matches:
        try:
            socket.default_value = value
            return True
        except Exception:
            continue
    return False


def _post_feed(ng, src, node, key="Image"):
    if src is None or node is None:
        return False
    try:
        ng.links.new(src, node.inputs[key])
        return True
    except Exception:
        return False


def _post_grain_plate(size=512, seed=1234, name="GreelGrain"):
    """Packed, deterministic noise plate used as the film-grain overlay."""
    existing = bpy.data.images.get(name)
    if existing is not None and existing.has_data:
        return existing
    rng = random.Random(seed)
    pixels = [0.0] * (size * size * 4)
    for i in range(0, len(pixels), 4):
        v = rng.random()
        pixels[i] = pixels[i + 1] = pixels[i + 2] = v
        pixels[i + 3] = 1.0
    plate = bpy.data.images.new(name, size, size, alpha=False)
    plate.pixels = pixels
    plate.pack()
    return plate


def _post_blend(ng, src, overlay, factor, blend):
    """Blend `overlay` over `src`; returns the blended socket, or `src` on failure."""
    node = _post_node(ng, "CompositorNodeMixRGB", "ShaderNodeMixRGB", "ShaderNodeMix")
    if node is None or not _post_set(node, "Factor", factor):
        return src
    try:
        if hasattr(node, "data_type"):
            node.data_type = 'RGBA'
        node.blend_type = blend
    except Exception:
        pass
    a_key = "Color1" if "Color1" in node.inputs else "A"
    b_key = "Color2" if "Color2" in node.inputs else "B"
    if not (_post_feed(ng, src, node, a_key) and _post_feed(ng, overlay, node, b_key)):
        return src
    return node.outputs["Color"] if "Color" in node.outputs else node.outputs["Result"]


def setup_post(scene, res=(1920, 1080)):
    """Compositor post chain: bloom, grade, chromatic aberration, vignette,
    sharpen and film grain. EEVEE Next has no bloom toggle, so the whole look
    lives here and every render (hero and detail views) picks it up."""
    ng = bpy.data.node_groups.new("GreelComposite", 'CompositorNodeTree')
    try:
        ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    except Exception:
        pass

    rl = _post_node(ng, "CompositorNodeRLayers")
    out = _post_node(ng, "NodeGroupOutput")
    image = rl.outputs["Image"] if rl is not None else None

    # 1. Bloom on the emissive lamps, crystals and windows.
    glare = _post_node(ng, "CompositorNodeGlare")
    for kind in ('Bloom', 'Fog Glow', 'Streaks'):
        if _post_set(glare, "Type", kind):
            break
    _post_set(glare, "Quality", 'High')
    _post_set(glare, "Threshold", POST["bloom_threshold"])
    _post_set(glare, "Size", POST["bloom_size"])
    _post_set(glare, "Strength", POST["bloom_strength"])
    _post_set(glare, "Smoothness", 0.35)
    if _post_feed(ng, image, glare):
        image = glare.outputs["Image"]

    # 2. Grade in ASC-CDL form: additive offset cools the black point, slope
    # warms the highlights. (Lift/Gamma/Gain is a raw multiplier on 5.3 and
    # blows the frame out, so it is deliberately not used.)
    grade = _post_node(ng, "CompositorNodeColorBalance")
    _post_set(grade, "Type", 'Offset/Power/Slope (ASC-CDL)')
    _post_set(grade, "Offset", POST["shadow_lift"])
    _post_set(grade, "Power", (1.0, 1.0, 1.0, 1.0))
    _post_set(grade, "Slope", POST["highlight_gain"])
    if _post_feed(ng, image, grade):
        image = grade.outputs["Image"]

    sat = _post_node(ng, "CompositorNodeHueSat")
    _post_set(sat, "Saturation", POST["saturation"])
    if _post_feed(ng, image, sat):
        image = sat.outputs["Image"]

    # 3. Lens: a touch of chromatic fringing, no geometric distortion.
    lens = _post_node(ng, "CompositorNodeLensdist")
    _post_set(lens, "Distortion", 0.0)
    _post_set(lens, "Dispersion", POST["dispersion"])
    _post_set(lens, "Fit", True)
    if _post_feed(ng, image, lens):
        image = lens.outputs["Image"]

    # 4. Grain, added before the vignette so the edges swallow it like film does.
    # A packed noise plate, because texture/shader noise nodes do not evaluate
    # inside a compositor tree on 5.3.
    plate = _post_grain_plate()
    if plate is not None:
        src = _post_node(ng, "CompositorNodeImage")
        if src is not None:
            src.image = plate
            image = _post_blend(ng, image, src.outputs["Image"], POST["grain"], 'OVERLAY')

    # 5. Vignette: soft ellipse mask multiplied back over the frame.
    msk = _post_node(ng, "CompositorNodeEllipseMask")
    _post_set(msk, "Size", (0.95, 0.90))
    vblur = _post_node(ng, "CompositorNodeBlur")
    _post_set(vblur, "Size", (0.08 * res[1], 0.08 * res[1]))
    _post_set(vblur, "Type", 'Gaussian')
    if msk is not None and _post_feed(ng, msk.outputs["Mask"], vblur, "Image"):
        image = _post_blend(ng, image, vblur.outputs["Image"], POST["vignette"], 'MULTIPLY')

    # 6. Unsharp mask last. The Filter node's sharpen modes darken the frame by
    # ~17%, so detail is added back as image + (image - blur) * amount instead.
    sblur = _post_node(ng, "CompositorNodeBlur")
    radius = max(1.5, res[1] * 0.0022)
    _post_set(sblur, "Size", (radius, radius))
    _post_set(sblur, "Type", 'Gaussian')
    if sblur is not None and _post_feed(ng, image, sblur):
        diff = _post_node(ng, "ShaderNodeVectorMath")
        boost = _post_node(ng, "ShaderNodeVectorMath")
        merged = _post_node(ng, "ShaderNodeVectorMath")
        if diff is not None and boost is not None and merged is not None:
            diff.operation = 'SUBTRACT'
            _post_feed(ng, image, diff, "Vector")
            ng.links.new(sblur.outputs["Image"], diff.inputs[1])
            boost.operation = 'SCALE'
            ng.links.new(diff.outputs["Vector"], boost.inputs[0])
            _post_set(boost, "Scale", POST["sharpen"])
            merged.operation = 'ADD'
            _post_feed(ng, image, merged, "Vector")
            ng.links.new(boost.outputs["Vector"], merged.inputs[1])
            image = merged.outputs["Vector"]

    if out is not None and image is not None:
        _post_feed(ng, image, out, "Image")
    scene.compositing_node_group = ng
    scene.render.use_compositing = True
    return ng


def setup_render(res=(1920, 1080), samples=64, exposure=0.76, bloom=0.9):
    scene = bpy.context.scene
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    ee = getattr(scene, "eevee", None)
    if ee is not None:
        for attr, val in (("taa_render_samples", samples),
                          ("use_raytracing", True),
                          ("use_volumetric_shadows", True),
                          ("volumetric_start", 1.0),
                          ("volumetric_end", 950.0),
                          ("volumetric_tile_size", '8')):
            if hasattr(ee, attr):
                try:
                    setattr(ee, attr, val)
                except Exception:
                    pass
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    for look in ('AgX - Base Contrast', 'AgX - Medium High Contrast',
                 'Base Contrast'):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = exposure
    setup_post(scene, res)
    scene.render.filepath = RENDER_DIR + r"\greel_scene.png"
    return scene


def make_camera(col, loc, target, lens=55.0, ortho=None):
    cam_data = bpy.data.cameras.new("GREEL_CAM")
    cam_data.lens = lens
    cam_data.clip_start = 1.0
    cam_data.clip_end = 1600.0
    if ortho:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new("GREEL_CAM", cam_data)
    cam.location = loc
    col.objects.link(cam)
    aim(cam, target)
    bpy.context.scene.camera = cam
    return cam


def sun(col, name, strength=0.55, color=(0.5, 0.55, 1.0), rot=(58, 0, -35), angle=4.0):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = strength
    ld.color = color[:3]
    ld.angle = math.radians(angle)
    obj = bpy.data.objects.new(name, ld)
    obj.rotation_euler = Euler([math.radians(a) for a in rot], 'XYZ')
    col.objects.link(obj)
    return obj
