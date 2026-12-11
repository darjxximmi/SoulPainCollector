"""Dump the Greel scene layout: object name, collection, location, dimensions, rotation."""
import bpy, json, os, sys

out = []
for ob in bpy.context.scene.objects:
    if ob.type not in {"MESH", "LIGHT", "EMPTY", "CURVE"}:
        continue
    cols = [c.name for c in ob.users_collection]
    d = ob.dimensions
    l = ob.location
    out.append({
        "n": ob.name,
        "c": cols[0] if cols else "",
        "t": ob.type,
        "loc": [round(l.x, 1), round(l.y, 1), round(l.z, 1)],
        "dim": [round(d.x, 1), round(d.y, 1), round(d.z, 1)],
        "rz": round(ob.rotation_euler.z, 3),
        "data": ob.data.name if ob.data else "",
    })

cam = bpy.context.scene.camera
meta = {
    "count": len(out),
    "camera": None if not cam else {
        "loc": [round(v, 1) for v in cam.location],
        "rot": [round(v, 4) for v in cam.rotation_euler],
        "lens": cam.data.lens,
        "sensor": cam.data.sensor_width,
    },
    "render": {"res": list(bpy.context.scene.render.resolution_x, ) if False else [
        bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y]},
}
path = os.path.join(os.path.dirname(bpy.data.filepath), "greel_layout.json")
with open(path, "w") as f:
    json.dump({"meta": meta, "objects": out}, f)
print("WROTE", path, len(out))
