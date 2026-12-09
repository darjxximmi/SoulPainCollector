"""Rebuild the joined SM_Cathedral and export it at Unreal scale.

The 108 individual pieces stay in the CATHEDRAL collection. Copies are joined
only for the FBX, then removed again.
"""

import bpy
import os
from mathutils import Matrix

ROOT = r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector"
FBX_DIR = os.path.join(ROOT, "ArtSource", "Greel", "FBX")


def _tris(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def go():
    col = bpy.data.collections["CATHEDRAL"]
    parts = [o for o in col.objects if o.type == 'MESH']

    for obj in parts:
        bpy.context.view_layer.objects.active = obj
        for m in list(obj.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except RuntimeError:
                obj.modifiers.remove(m)

    bpy.ops.object.select_all(action='DESELECT')
    copies = []
    for obj in parts:
        dup = obj.copy()
        dup.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(dup)
        copies.append(dup)
    for obj in copies:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = "SM_Cathedral"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    joined.data.transform(Matrix.Translation((0, 5.5, 0)))
    if _tris(joined) > 25000:
        m = joined.modifiers.new("Decimate", 'DECIMATE')
        m.ratio = 25000.0 / float(_tris(joined))
        bpy.ops.object.modifier_apply(modifier=m.name)

    # simple UCX box, same rule as the other buildings
    pts = [v.co for v in joined.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    centre = [(hi[i] + lo[i]) / 2.0 for i in range(3)]
    size = [max(hi[i] - lo[i], 0.1) for i in range(3)]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=centre)
    box = bpy.context.object
    box.name = "UCX_SM_Cathedral_00"
    box.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    box.parent = joined
    box.location = centre

    bpy.ops.object.select_all(action='DESELECT')
    joined.select_set(True)
    box.select_set(True)
    bpy.context.view_layer.objects.active = joined
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(FBX_DIR, "SM_Cathedral.fbx"),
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
    print("CATHEDRAL_EXPORT tris=%d size=%s" % (_tris(joined), [round(s, 2) for s in size]))
    bpy.data.objects.remove(box, do_unlink=True)
    bpy.data.objects.remove(joined, do_unlink=True)
