"""Shared helpers for the Greel level Blender asset kit.

Every asset is built from primitives and the kit's modifier list. Stage
functions live in greel_stage_*.py and are run through the Blender MCP addon.
"""

import bmesh
import bpy
import math
import os
from mathutils import Matrix, Vector

# The code runs inside Blender through exec(), so there is no __file__.
ROOT = r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector"
OUT_DIR = os.path.join(ROOT, "ArtSource", "Greel")
FBX_DIR = os.path.join(OUT_DIR, "FBX")
BLEND_PATH = os.path.join(OUT_DIR, "Greel_Level.blend")

BEVEL_W = 0.03
BEVEL_SEG = 2
UV_ANGLE = 66.0
UV_MARGIN = 0.02

_slots = {}


# --------------------------------------------------------------------------
# scene setup
# --------------------------------------------------------------------------

def ensure_dirs():
    os.makedirs(FBX_DIR, exist_ok=True)


def clear_default_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.curves):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def save():
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)


# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------

def srgb(hex_text):
    hex_text = hex_text.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(hex_text[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def _principled(name, base, rough, metal, emit=None, strength=0.0, transmission=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs["Base Color"].default_value = (*srgb(base), 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*srgb(emit), 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    if transmission:
        key = "Transmission Weight" if "Transmission Weight" in bsdf.inputs else "Transmission"
        bsdf.inputs[key].default_value = transmission
    mat.diffuse_color = (*srgb(base), 1.0)
    mat.roughness = rough
    mat.metallic = metal
    return mat


MATERIAL_TABLE = [
    ("M_Wood_Weathered", "#6B4A32", 0.85, 0.0, None, 0.0, 0.0),
    ("M_Metal_Corrugated", "#5A5F66", 0.55, 0.8, None, 0.0, 0.0),
    ("M_Metal_Rust", "#7A3E22", 0.75, 0.6, None, 0.0, 0.0),
    ("M_Stone_Gothic", "#3A3640", 0.8, 0.0, None, 0.0, 0.0),
    ("M_Flagstone", "#4A4550", 0.9, 0.0, None, 0.0, 0.0),
    ("M_Neon_Pink", "#FF2E88", 0.3, 0.0, "#FF2E88", 8.0, 0.0),
    ("M_Neon_Cyan", "#2EF2FF", 0.3, 0.0, "#2EF2FF", 8.0, 0.0),
    ("M_Neon_Amber", "#FFB347", 0.3, 0.0, "#FFB347", 6.0, 0.0),
    ("M_Crystal_Violet", "#8A3CFF", 0.1, 0.0, "#8A3CFF", 4.0, 0.6),
    ("M_Crystal_Cyan", "#3CE8FF", 0.1, 0.0, "#3CE8FF", 4.0, 0.6),
    ("M_Rune_Red", "#FF1E3C", 0.4, 0.0, "#FF1E3C", 10.0, 0.0),
    ("M_Glass_Rose", "#C0142C", 0.2, 0.0, "#C0142C", 5.0, 0.0),
    ("M_Dirt_Road", "#6E5A48", 0.95, 0.0, None, 0.0, 0.0),
    ("M_Rubber_Black", "#1A1A1A", 0.6, 0.0, None, 0.0, 0.0),
]


def make_shared_materials():
    for name, base, rough, metal, emit, strength, transmission in MATERIAL_TABLE:
        _principled(name, base, rough, metal, emit, strength, transmission)
    _canvas_stripe()
    return collection("MATERIALS")


def _canvas_stripe():
    mat = bpy.data.materials.get("M_Canvas_Stripe") or bpy.data.materials.new("M_Canvas_Stripe")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
    coord = nodes.new('ShaderNodeTexCoord')
    wave = nodes.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 4.0
    wave.inputs["Distortion"].default_value = 0.0
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*srgb("#B8463C"), 1.0)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (*srgb("#E6D7B8"), 1.0)
    links.new(coord.outputs["Generated"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Metallic"].default_value = 0.0
    mat.diffuse_color = (*srgb("#B8463C"), 1.0)


def mat(name):
    return bpy.data.materials[name]


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------

def _place(obj, color):
    if color:
        obj.data.materials.append(mat(color))
    return obj


def cube(name, size, loc=(0, 0, 0), rot=(0, 0, 0), color=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return _place(obj, color)


def cyl(name, r, h, loc=(0, 0, 0), rot=(0, 0, 0), sides=32, color=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=h,
                                        location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    return _place(obj, color)


def cone(name, r_bottom, h, loc=(0, 0, 0), rot=(0, 0, 0), sides=8, r_top=0.0, color=None):
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r_bottom, radius2=r_top,
                                    depth=h, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    return _place(obj, color)


def sphere(name, r, loc=(0, 0, 0), seg=32, rings=16, color=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    obj = bpy.context.object
    obj.name = name
    return _place(obj, color)


def plane(name, sx, sy, loc=(0, 0, 0), rot=(0, 0, 0), color=None):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (sx, sy, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return _place(obj, color)


def torus(name, major, minor, loc=(0, 0, 0), major_seg=48, minor_seg=12, color=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc)
    obj = bpy.context.object
    obj.name = name
    return _place(obj, color)


def mesh_from_bm(name, bm, color=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    return _place(obj, color)


# --------------------------------------------------------------------------
# modifiers
# --------------------------------------------------------------------------

def bevel(obj, width=BEVEL_W, segments=BEVEL_SEG):
    m = obj.modifiers.new("Bevel", 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(40)
    return m


def solidify(obj, thickness, offset=-1.0):
    m = obj.modifiers.new("Solidify", 'SOLIDIFY')
    m.thickness = thickness
    m.offset = offset
    return m


def array(obj, count, offset=(0, 0, 0), rel=(0, 0, 0)):
    m = obj.modifiers.new("Array", 'ARRAY')
    m.count = count
    m.use_relative_offset = bool(rel)
    m.use_constant_offset = True
    m.constant_offset_displace = offset
    m.relative_offset_displace = rel
    return m


def mirror(obj, axis='X'):
    m = obj.modifiers.new("Mirror", 'MIRROR')
    m.use_axis[0] = axis == 'X'
    m.use_axis[1] = axis == 'Y'
    m.use_axis[2] = axis == 'Z'
    return m


def displace(obj, strength, scale=0.25, wood_bands=False, direction='NORMAL'):
    tex = bpy.data.textures.new(obj.name + "_tex", type='WOOD' if wood_bands else 'CLOUDS')
    if wood_bands:
        tex.wood_type = 'BANDS'
        tex.bands_direction = 'X'
        tex.noise_scale = scale
    else:
        tex.noise_scale = scale
    m = obj.modifiers.new("Displace", 'DISPLACE')
    m.texture = tex
    m.strength = strength
    m.direction = direction
    m.texture_coords = 'GLOBAL'
    return m


def decimate(obj, ratio):
    m = obj.modifiers.new("Decimate", 'DECIMATE')
    m.ratio = ratio
    return m


def boolean_diff(obj, cutter, delete=True):
    m = obj.modifiers.new("Boolean", 'BOOLEAN')
    m.operation = 'DIFFERENCE'
    m.object = cutter
    m.solver = 'EXACT'
    apply_mods(obj)
    if delete:
        bpy.data.objects.remove(cutter, do_unlink=True)
    return obj


def apply_mods(obj):
    bpy.context.view_layer.objects.active = obj
    for m in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=m.name)
        except RuntimeError:
            obj.modifiers.remove(m)


def subdivide_axis(obj, cuts, axis='X'):
    """Cut a mesh along one axis so a Curve modifier can bend it."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    index = "XYZ".index(axis)
    edges = []
    for e in bm.edges:
        if abs(e.verts[0].co[index] - e.verts[1].co[index]) > 1e-6:
            edges.append(e)
    if edges:
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=False)
    bm.to_mesh(me)
    bm.free()


def divide_face(obj, cuts):
    """Subdivide every edge: gives a plane enough grid to rise in the middle."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cuts, use_grid_fill=True)
    bm.to_mesh(obj.data)
    bm.free()


# --------------------------------------------------------------------------
# curves
# --------------------------------------------------------------------------

def bezier(name, points, radius=0.02, cyclic=False, color=None):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 12
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    spline = cu.splines.new('BEZIER')
    spline.bezier_points.add(len(points) - 1)
    for bp, p in zip(spline.bezier_points, points):
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(obj)
    if color:
        obj.data.materials.append(mat(color))
    return obj


def arc_curve(name, radius, angle_deg, steps=6):
    points = []
    for i in range(steps + 1):
        a = math.radians(angle_deg) * i / float(steps)
        points.append((radius * math.sin(a), -radius * (1 - math.cos(a)), 0.0))
    return bezier(name, points)


def curve_modifier(obj, curve, axis='POS_X'):
    m = obj.modifiers.new("Curve", 'CURVE')
    m.object = curve
    m.deform_axis = axis
    return m


def to_mesh(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object


# --------------------------------------------------------------------------
# finish: apply, join, uv, pivot, export, park
# --------------------------------------------------------------------------

def tris(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def uv_smart(obj, angle=UV_ANGLE, margin=UV_MARGIN):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode='OBJECT')


def add_ucx(obj, name):
    """A simple UCX_ box the size of the asset, as a child, for Unreal collision."""
    bpy.context.view_layer.update()
    pts = [Vector(c) for c in obj.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    size = hi - lo
    center = (hi + lo) / 2.0
    box = cube("UCX_%s_00" % name, (max(size.x, 0.1), max(size.y, 0.1), max(size.z, 0.1)),
               loc=(center.x, center.y, center.z))
    box.parent = obj
    box.location = center
    return box


def export_fbx(obj, name, extra=None):
    ensure_dirs()
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    for other in (extra or []):
        other.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(FBX_DIR, name + ".fbx"),
        use_selection=True,
        object_types={'MESH'},
        apply_scale_options='FBX_SCALE_ALL',
        bake_anim=False,
        mesh_smooth_type='FACE',
        path_mode='AUTO',
        embed_textures=False,
        axis_forward='-Z',
        axis_up='Y',
    )


GROUP_ROW = {"ROAD": 0, "CRYSTALS": -60, "ZONES": -120, "TOWN": -180,
              "BAZAAR": -240, "ARENA": -300, "CATHEDRAL": -360}


def park(obj, group):
    col = collection(group)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    index = len(col.objects) - 1
    obj.location = ((index % 8) * 24.0, GROUP_ROW.get(group, 0) + (index // 8) * 24.0, 0.0)


def finish(objs, name, group, uv=True, budget=None, pivot=True):
    objs = [o for o in objs if o is not None]
    for o in objs:
        apply_mods(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    if budget and tris(obj) > budget:
        ratio = max(0.05, budget / float(tris(obj)))
        decimate(obj, min(0.95, ratio))
        apply_mods(obj)

    if pivot:
        pts = [Vector(c) for c in obj.bound_box]
        off = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2.0,
                      (min(p.y for p in pts) + max(p.y for p in pts)) / 2.0,
                      min(p.z for p in pts)))
        obj.data.transform(Matrix.Translation(-off))
        obj.location = (0, 0, 0)

    if uv and len(obj.data.polygons):
        uv_smart(obj)

    export_fbx(obj, name)
    park(obj, group)
    print("%-24s tris=%5d" % (name, tris(obj)))
    return obj


def remove_asset(name):
    obj = bpy.data.objects.get(name)
    if obj is not None:
        bpy.data.objects.remove(obj, do_unlink=True)


def report():
    lines = []
    for group in sorted(GROUP_ROW):
        col = bpy.data.collections.get(group)
        if col:
            lines.append("%s: %d assets" % (group, len(col.objects)))
    print("\n".join(lines))
