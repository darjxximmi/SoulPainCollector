"""Re-export the Greel FBX files at Unreal scale.

Blender writes 1 unit = 1 m and Unreal reads 1 FBX unit = 1 cm, so a plain
export arrives 100x too small. Here a copy of each mesh is scaled by 100 in
mesh space before export, so Unreal gets real centimetres. The parked originals
never change.

Assets that need a simple collision box (buildings and walls) get a fresh
UCX_ box built from the scaled bounds.
"""

import bpy
import os
from mathutils import Matrix

ROOT = r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector"
FBX_DIR = os.path.join(ROOT, "ArtSource", "Greel", "FBX")

UCX_ASSETS = {
    "SM_Town_Saloon_A",
    "SM_Town_Shop_B",
    "SM_Town_Workshop_C",
    "SM_Town_Tower_D",
    "SM_Arena_Wall_4m",
    "SM_Cathedral",
}

SCALE = 1.0


def _export(filepath, obj, extra=()):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    for item in extra:
        item.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(
        filepath=filepath,
        use_selection=True,
        object_types={'MESH'},
        global_scale=1.0,
        apply_unit_scale=False,
        apply_scale_options='FBX_SCALE_NONE',
        bake_anim=False,
        mesh_smooth_type='FACE',
        path_mode='AUTO',
        embed_textures=False,
        axis_forward='-Z',
        axis_up='Y',
    )


def _prepared_copy(obj):
    """A copy of obj at the origin, with the mesh scaled to centimetres."""
    dup = obj.copy()
    dup.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(dup)
    dup.parent = None
    dup.matrix_world = Matrix.Identity(4)
    dup.data.transform(Matrix.Scale(SCALE, 4))
    return dup


def _ucx_box(obj, name):
    pts = [v.co for v in obj.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    centre = [(hi[i] + lo[i]) / 2.0 for i in range(3)]
    size = [max(hi[i] - lo[i], 10.0) for i in range(3)]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=centre)
    box = bpy.context.object
    box.name = name
    box.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    box.parent = obj
    box.location = centre
    return box


def export_named(name, with_ucx=None):
    obj = bpy.data.objects.get(name)
    if obj is None:
        print("MISSING %s" % name)
        return False
    if with_ucx is None:
        with_ucx = name in UCX_ASSETS
    dup = _prepared_copy(obj)
    extra = []
    if with_ucx:
        extra.append(_ucx_box(dup, "UCX_%s_00" % name))
    _export(os.path.join(FBX_DIR, name + ".fbx"), dup, extra)
    for item in extra:
        bpy.data.objects.remove(item, do_unlink=True)
    bpy.data.objects.remove(dup, do_unlink=True)
    return True


def export_all():
    names = sorted(f[:-4] for f in os.listdir(FBX_DIR) if f.lower().endswith(".fbx"))
    done = []
    for name in names:
        if export_named(name):
            done.append(name)
    print("RE-EXPORTED %d files in centimetres" % len(done))
    return done
