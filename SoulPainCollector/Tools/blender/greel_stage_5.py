"""Stage 5: the bazaar plaza pieces."""

import math


def stage_5():
    ensure_dirs()
    _bazaar_floor()
    _stall_tent()
    _stall_goods()
    _well()
    _string_lights()
    _lantern()
    save()
    report()


def _bazaar_floor():
    floor = cyl("floor", 1.0, 0.15, loc=(0, 0, 0.075), sides=64, color="M_Flagstone")
    floor.scale = (22.5, 10.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel(floor, 0.02)
    finish([floor], "SM_Bazaar_Floor", "BAZAAR", budget=1000)


def _stall_tent():
    table = cube("table", (2.5, 1.2, 0.9), loc=(0, 0, 0.45), color="M_Wood_Weathered")
    bevel(table, 0.03, 2)
    parts = [table]
    for x in (-1.15, 1.15):
        for y in (-0.5, 0.5):
            pole = cyl("pole_%s_%s" % (x, y), 0.04, 2.5, loc=(x, y, 1.25), sides=10,
                       color="M_Metal_Rust")
            parts.append(pole)
    roof = plane("roof", 3.0, 1.8, loc=(0, 0, 2.6), color="M_Canvas_Stripe")
    divide_face(roof, 1)
    bm = bmesh.new()
    bm.from_mesh(roof.data)
    for v in bm.verts:
        if abs(v.co.x) < 0.01:
            v.co.z += 0.4
    bm.to_mesh(roof.data)
    bm.free()
    solidify(roof, 0.03)
    parts.append(roof)
    finish(parts, "SM_Stall_Tent", "BAZAAR", budget=1200)


def _stall_goods():
    parts = []
    for i, (x, y) in enumerate(((-0.8, -0.25), (-0.35, 0.2), (0.1, -0.3))):
        crate = cube("crate_%d" % i, (0.35, 0.35, 0.3), loc=(x, y, 1.05),
                     color="M_Wood_Weathered")
        bevel(crate, 0.02)
        parts.append(crate)
    for i, (x, y) in enumerate(((0.5, -0.2), (0.75, 0.25))):
        sack = sphere("sack_%d" % i, 0.18, loc=(x, y, 1.04), seg=14, rings=8,
                      color="M_Canvas_Stripe")
        sack.scale = (1.0, 0.9, 0.75)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        parts.append(sack)
    barrel = cyl("barrel", 0.17, 0.42, loc=(1.0, -0.35, 1.11), sides=14,
                 color="M_Metal_Rust")
    parts.append(barrel)
    finish(parts, "SM_Stall_Goods", "BAZAAR", budget=1000)


def _well():
    wall = cyl("welling", 1.2, 0.9, loc=(0, 0, 0.45), sides=24, color="M_Stone_Gothic")
    inner = cyl("inner", 0.9, 1.0, loc=(0, 0, 0.5), sides=24)
    boolean_diff(wall, inner)
    bevel(wall, 0.02)
    parts = [wall]
    for x in (-1.0, 1.0):
        post = cube("post_%s" % x, (0.12, 0.12, 2.2), loc=(x, 0, 2.0),
                    color="M_Wood_Weathered")
        parts.append(post)
    roof = cone("roof", 1.55, 0.9, loc=(0, 0, 3.35), sides=4, rot=(0, 0, math.radians(45)),
                color="M_Wood_Weathered")
    parts.append(roof)
    finish(parts, "SM_Well_Center", "BAZAAR", budget=1200)


def _sag(t, span=2.7, high=2.6, low=2.0):
    x = -span + 2.0 * span * t
    return (x, 0.0, low + (high - low) * (2.0 * t - 1.0) ** 2)


def _string_lights():
    points = [(-2.7, 0, 2.6), (-1.4, 0, 2.15), (0, 0, 2.0), (1.4, 0, 2.15), (2.7, 0, 2.6)]
    path = bezier("wire_path", points, radius=0.012, color="M_Rubber_Black")
    wire = to_mesh(path)

    bulbs = []
    count = 12
    for i in range(count):
        t = i / float(count - 1)
        p = _sag(t)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.05, location=p)
        bulb = bpy.context.object
        bulb.name = "bulb_%d" % i
        bulb.data.materials.append(mat("M_Neon_Amber"))
        bulbs.append(bulb)
    finish([wire] + bulbs, "SM_StringLights", "BAZAAR", budget=1500)


def rebuild_stringlights():
    remove_asset("SM_StringLights")
    _string_lights()
    save()
    report()


def _lantern():
    body = cyl("body", 0.14, 0.34, loc=(0, 0, 0.35), sides=8, color="M_Metal_Rust")
    core = cyl("core", 0.1, 0.28, loc=(0, 0, 0.35), sides=8, color="M_Neon_Amber")
    cap = cone("cap", 0.18, 0.14, loc=(0, 0, 0.59), sides=8, color="M_Metal_Rust")
    hook = torus("hook", 0.05, 0.012, loc=(0, 0, 0.7), major_seg=16, minor_seg=6,
                 color="M_Metal_Rust")
    bevel(body, 0.01)
    finish([body, core, cap, hook], "SM_Lantern", "BAZAAR", budget=1000)
