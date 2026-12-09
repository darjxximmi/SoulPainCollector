"""Render a quick preview of named assets so the shapes can be checked."""

import math
import os

SHOT_DIR = os.path.join(ROOT, "Tools", "blender", "_shots")


def _setup():
    os.makedirs(SHOT_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 900
    scene.render.resolution_y = 675
    scene.render.resolution_percentage = 100
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        scene.render.engine = 'BLENDER_EEVEE'
    try:
        scene.eevee.taa_render_samples = 16
    except AttributeError:
        pass
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.05, 0.055, 0.07, 1.0)
        bg.inputs[1].default_value = 1.0

    cam_data = bpy.data.cameras.new("chk_cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("chk_cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    sun_data = bpy.data.lights.new("chk_sun", 'SUN')
    sun_data.energy = 4.0
    sun = bpy.data.objects.new("chk_sun", sun_data)
    sun.rotation_euler = (math.radians(52), 0, math.radians(40))
    scene.collection.objects.link(sun)

    fill_data = bpy.data.lights.new("chk_fill", 'SUN')
    fill_data.energy = 1.5
    fill = bpy.data.objects.new("chk_fill", fill_data)
    fill.rotation_euler = (math.radians(65), 0, math.radians(-135))
    scene.collection.objects.link(fill)
    return cam, cam_data


def render_set(objs, label, factor=1.0, height=0.55):
    cam, cam_data = _setup()
    scene = bpy.context.scene
    objs = list(objs)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o not in objs
    pts = []
    for obj in objs:
        pts += [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    center = Vector((sum(p.x for p in pts) / len(pts),
                     sum(p.y for p in pts) / len(pts),
                     sum(p.z for p in pts) / len(pts)))
    size = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
    dist = size * factor
    cam.location = center + Vector((dist * 0.8, -dist * 0.95, dist * height))
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(SHOT_DIR, label + ".png")
    bpy.ops.render.render(write_still=True)
    print("shot:", scene.render.filepath)


def render(names):
    cam, cam_data = _setup()
    scene = bpy.context.scene
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for name in names:
        obj = bpy.data.objects.get(name)
        if obj is None:
            print("missing:", name)
            continue
        for o in meshes:
            o.hide_render = o is not obj
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        center = Vector((sum(p.x for p in pts) / 8.0,
                         sum(p.y for p in pts) / 8.0,
                         sum(p.z for p in pts) / 8.0))
        size = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
        dist = size * 1.5 + 1.0
        cam.location = center + Vector((dist * 0.85, -dist * 1.0, dist * 0.62))
        cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(SHOT_DIR, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("shot:", scene.render.filepath)
