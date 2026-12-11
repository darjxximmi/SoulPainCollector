"""Plot L_Greel_Map as a top-down plan from the actor dump (verification, not an engine render)."""
import bpy
import json
import math
import os

ROOT = r"C:/Users/AumD/Documents/Solo Mobile Game Project/SoulPainCollector/SoulPainCollector/"
rows = json.load(open(ROOT + "Saved/greel_actors.json"))

COLORS = {
    "RdMain": (1.0, 0.55, 0.15), "RdSpur": (1.0, 0.55, 0.15), "RdBazaar": (1.0, 0.55, 0.15),
    "Town": (0.95, 0.35, 0.65), "Walk": (0.7, 0.5, 0.35), "TownProp": (0.5, 0.4, 0.3),
    "Neon": (1.0, 0.2, 0.7), "NeonL": (1.0, 0.2, 0.7), "Holo": (0.6, 0.3, 1.0),
    "Lantern": (1.0, 0.7, 0.3), "LanternL": (1.0, 0.7, 0.3), "Lights": (1.0, 0.7, 0.3),
    "Bazaar": (0.95, 0.45, 0.2), "ArenaA": (1.0, 0.15, 0.2), "ArenaB": (1.0, 0.15, 0.35),
    "Cath": (0.95, 0.75, 0.35), "scatter": (0.35, 0.55, 0.75),
}
DEFAULT = (0.4, 0.4, 0.45)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [
    e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_WORKBENCH"
scn.render.resolution_x = 1500
scn.render.resolution_y = 1500
scn.render.film_transparent = False
scn.world = bpy.data.worlds.new("W")
scn.world.color = (0.02, 0.015, 0.04)

mat_cache = {}
def mat(rgb):
    key = tuple(round(c, 2) for c in rgb)
    if key in mat_cache:
        return mat_cache[key]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (rgb[0], rgb[1], rgb[2], 1)
    em.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    mat_cache[key] = m
    return m

verts_all, faces_all, mat_idx, mat_list = [], [], [], []
for a in rows:
    f = a.get("f") or [0, 0]
    w, h = f[0], f[1]
    if w <= 0 or h <= 0 or w > 300 or h > 300:
        continue
    w = max(w, 1.2)
    h = max(h, 1.2)
    key = a["l"].split("_")[0]
    rgb = COLORS.get(key, DEFAULT)
    yaw = math.radians(a.get("yaw", 0.0))
    cx, cy = a["x"], a["y"]
    pts = []
    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lx, ly = dx * w / 2, dy * h / 2
        pts.append((cx + lx * math.cos(yaw) - ly * math.sin(yaw),
                    cy + lx * math.sin(yaw) + ly * math.cos(yaw)))
    base = len(verts_all)
    verts_all += [(p[0], p[1], 0.0) for p in pts]
    faces_all.append((base, base + 1, base + 2, base + 3))
    key2 = tuple(round(c, 2) for c in rgb)
    if key2 not in mat_list:
        mat_list.append(key2)
    mat_idx.append(mat_list.index(key2))

mesh = bpy.data.meshes.new("plan")
mesh.from_pydata(verts_all, [], faces_all)
mesh.update()
ob = bpy.data.objects.new("plan", mesh)
bpy.context.collection.objects.link(ob)
for rgb in mat_list:
    ob.data.materials.append(mat(rgb))
for poly, i in zip(ob.data.polygons, mat_idx):
    poly.material_index = i

cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 470
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0, 0, 600)
cam.rotation_euler = (0, 0, 0)
scn.camera = cam
scn.render.filepath = ROOT + "Saved/GreelRenders/greel_plan.png"
bpy.ops.render.render(write_still=True)
print("PLAN OK", scn.render.filepath)
