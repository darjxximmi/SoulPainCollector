"""Stage 7: the gothic cathedral, built as numbered pieces in CATHEDRAL."""

import math

Z_FLOOR = 0.0        # nave floor
Z_DOOR = 1.8         # top of the front stairs
FACADE_Y = 0.0       # front face of the facade
NAVE_Y = 2.0         # facade back face / nave front
NAVE_BACK = 30.0


def gable_prism(name, width, depth, z0, z_ridge, color):
    """Cube with the top edge merged to a ridge line."""
    bm = bmesh.new()
    x = width / 2.0
    y = depth / 2.0
    a = bm.verts.new((-x, -y, z0))
    b = bm.verts.new((x, -y, z0))
    c = bm.verts.new((x, y, z0))
    d = bm.verts.new((-x, y, z0))
    e = bm.verts.new((0, -y, z_ridge))
    f = bm.verts.new((0, y, z_ridge))
    bm.faces.new((d, c, b, a))
    bm.faces.new((a, b, e))
    bm.faces.new((c, d, f))
    bm.faces.new((b, c, f, e))
    bm.faces.new((d, a, e, f))
    bm.normal_update()
    return mesh_from_bm(name, bm, color)


def lancet_cutter(name, width, height, depth, segments=14):
    """Pointed arch cutter as one clean solid: extruded arch profile.

    A joined box plus cylinder plus cone is self-intersecting, and the EXACT
    boolean solver can return an empty result for it, so build the profile.
    """
    bm = bmesh.new()
    hw = width / 2.0
    hs = height * 0.62
    profile = [(-hw, 0.0), (hw, 0.0)]
    for i in range(segments + 1):
        a = math.pi * i / segments
        profile.append((hw * math.cos(a), hs + (height - hs) * math.sin(a)))
    rings = []
    for y in (-depth / 2.0, depth / 2.0):
        rings.append([bm.verts.new((x, y, z)) for (x, z) in profile])
    count = len(profile)
    for i in range(count):
        a = rings[0][i]
        b = rings[0][(i + 1) % count]
        c = rings[1][(i + 1) % count]
        d = rings[1][i]
        bm.faces.new((a, b, c, d))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_from_bm(name, bm)


def _clear_cathedral():
    col = bpy.data.collections.get("CATHEDRAL")
    if col:
        for obj in list(col.objects):
            bpy.data.objects.remove(obj, do_unlink=True)


def stage_7():
    ensure_dirs()
    _clear_cathedral()
    parts = []
    parts.append(_nave())
    parts.append(_facade())
    parts += _doorway()
    parts.append(_rose_window())
    parts += _towers()
    parts += _buttresses()
    parts += _pinnacles()
    parts += _gargoyles()
    parts.append(_stairs())
    parts += _banners()
    _combine(parts)
    save()
    report()


# ---------------------------------------------------------------- 1 nave

def _nave():
    body = cube("CATHEDRAL_01_Nave", (16, 28, 18),
                loc=(0, NAVE_Y + 14, 9), color="M_Stone_Gothic")
    bevel(body, 0.05, 2)
    roof = gable_prism("nave_roof", 16.4, 28, 18, 26, "M_Stone_Gothic")
    roof.location = (0, NAVE_Y + 14, 0)
    bevel(roof, 0.04, 2)
    for obj in (body, roof):
        obj.name = "CATHEDRAL_01_Nave" if obj is body else "CATHEDRAL_01_Nave_roof"
    return [body, roof]


# ---------------------------------------------------------------- 2 facade

def _facade():
    front = cube("CATHEDRAL_02_Facade", (20, 2, 24), loc=(0, FACADE_Y + 1, 12),
                 color="M_Stone_Gothic")
    bevel(front, 0.05, 2)
    gable = gable_prism("facade_gable", 20.4, 2, 24, 30, "M_Stone_Gothic")
    gable.location = (0, FACADE_Y + 1, 0)
    bevel(gable, 0.04, 2)
    return [front, gable]


# ---------------------------------------------------------------- 3 doorway

def _doorway():
    facade = bpy.data.objects["CATHEDRAL_02_Facade"]
    door_w, door_h = 5.0, 9.0
    cutter = lancet_cutter("door_cutter", door_w, door_h, 4.0)
    cutter.location = (0, FACADE_Y + 1, Z_DOOR)
    boolean_diff(facade, cutter)

    parts = []
    for i in range(3):
        grow = 0.8 * (i + 1)
        ring = cube("arch_frame_%d" % i, (door_w + grow, 0.4, door_h + grow * 0.9),
                    loc=(0, FACADE_Y - 0.1 - i * 0.35, Z_DOOR + (door_h + grow * 0.9) / 2.0),
                    color="M_Stone_Gothic")
        hole = lancet_cutter("frame_cut_%d" % i, door_w, door_h, 1.2)
        hole.location = (0, FACADE_Y - 0.1 - i * 0.35, Z_DOOR)
        boolean_diff(ring, hole)
        bevel(ring, 0.03, 2)
        parts.append(ring)

    for x in (-1.2, 1.2):
        door = cube("door_%s" % x, (2.35, 0.16, door_h * 0.82),
                    loc=(x, FACADE_Y + 0.9, Z_DOOR + door_h * 0.41),
                    color="M_Metal_Rust")
        parts.append(door)
        for k in range(3):
            crack = cube("crack_%s_%d" % (x, k), (0.06, 0.03, 2.2),
                         loc=(x - 0.6 + k * 0.55, FACADE_Y + 0.8, Z_DOOR + 2.0 + k * 0.7),
                         color="M_Rune_Red")
            parts.append(crack)
    return parts


# ---------------------------------------------------------------- 4 rose window

def _rose_window():
    facade = bpy.data.objects["CATHEDRAL_02_Facade"]
    height = 16.0
    hole = cyl("rose_hole", 3.0, 3.0, loc=(0, FACADE_Y + 1, height),
               rot=(math.radians(90), 0, 0), sides=32)
    boolean_diff(facade, hole)

    parts = []
    glass = cyl("rose_glass", 2.95, 0.12, loc=(0, FACADE_Y + 1.2, height),
                rot=(math.radians(90), 0, 0), sides=32, color="M_Glass_Rose")
    parts.append(glass)
    for i in range(12):
        bar = cube("tracery_%d" % i, (0.1, 0.2, 5.6), loc=(0, FACADE_Y + 0.6, height),
                   color="M_Stone_Gothic")
        bar.rotation_euler = (0, math.radians(i * 30.0), 0)
        parts.append(bar)
    inner = torus("rose_inner", 1.6, 0.08, loc=(0, FACADE_Y + 0.6, height),
                  major_seg=32, minor_seg=6, color="M_Stone_Gothic")
    inner.rotation_euler = (math.radians(90), 0, 0)
    parts.append(inner)
    return parts


# ---------------------------------------------------------------- 5 towers

def _towers():
    parts = []
    for sign in (-1, 1):
        cx = sign * 7.0
        tower = cube("tower_%s" % sign, (6, 6, 30), loc=(cx, 1.0, 15.0),
                     color="M_Stone_Gothic")
        bevel(tower, 0.05, 2)
        parts.append(tower)

        for i in range(3):
            win = lancet_cutter("lancet_%s_%d" % (sign, i), 1.4, 3.6, 7.0)
            win.location = (cx, 1.0, 6.0 + i * 7.0)
            boolean_diff(tower, win)

        spire = cone("spire_%s" % sign, 3.0, 15.0, loc=(cx, 1.0, 37.5), sides=8,
                     color="M_Stone_Gothic")
        bevel(spire, 0.02)
        parts.append(spire)
        tip = cone("tip_%s" % sign, 0.35, 1.2, loc=(cx, 1.0, 45.6), sides=8,
                   color="M_Rune_Red")
        parts.append(tip)
    return parts


# ---------------------------------------------------------------- 6 buttresses

def _buttresses():
    parts = []
    for sign in (-1, 1):
        for i, y in enumerate((6.0, 11.0, 16.0, 21.0, 26.0)):
            pier = cube("pier_%s_%d" % (sign, i), (1.5, 2.0, 14.0),
                        loc=(sign * 9.6, y, 7.0), color="M_Stone_Gothic")
            bevel(pier, 0.04, 2)
            parts.append(pier)
            fly = bezier("fly_%s_%d" % (sign, i), [
                (sign * 9.6, y, 12.6),
                (sign * 9.2, y, 14.2),
                (sign * 8.6, y, 15.0),
                (sign * 8.0, y, 15.0),
            ], radius=0.35, color="M_Stone_Gothic")
            parts.append(to_mesh(fly))
            pin = cone("pin_%s_%d" % (sign, i), 0.55, 3.0,
                       loc=(sign * 9.6, y, 15.5), sides=4,
                       rot=(0, 0, math.radians(45)), color="M_Stone_Gothic")
            parts.append(pin)
    return parts


# ---------------------------------------------------------------- 7 pinnacles

def _pinnacles():
    parts = []
    ridge_y = [NAVE_Y + 4, NAVE_Y + 9, NAVE_Y + 14, NAVE_Y + 19, NAVE_Y + 24]
    for y in ridge_y:
        parts.append(cone("ridge_pin_%d" % int(y), 0.4, 3.0, loc=(0, y, 26.0),
                          sides=4, rot=(0, 0, math.radians(45)), color="M_Stone_Gothic"))
    for sign in (-1, 1):
        for y in (NAVE_Y + 2, NAVE_BACK - 2):
            parts.append(cone("corner_pin_%s_%d" % (sign, y), 0.4, 3.0,
                              loc=(sign * 8.2, y, 18.0), sides=4,
                              rot=(0, 0, math.radians(45)), color="M_Stone_Gothic"))
        for x in (-1, 1):
            parts.append(cone("facade_pin_%s_%s" % (sign, x), 0.4, 3.0,
                              loc=(sign * 10.2, x * 2.0, 24.0), sides=4,
                              rot=(0, 0, math.radians(45)), color="M_Stone_Gothic"))
    return parts


# ---------------------------------------------------------------- 8 gargoyles

def _gargoyles():
    parts = []
    for sign in (-1, 1):
        for y in (-2.2, 4.2):
            body = cube("garg_body_%s_%s" % (sign, y), (0.9, 1.1, 0.7),
                        loc=(sign * 7.0, y, 31.0), color="M_Stone_Gothic")
            head = sphere("garg_head_%s_%s" % (sign, y), 0.3,
                          loc=(sign * 7.9, y, 31.2), seg=12, rings=8,
                          color="M_Stone_Gothic")
            parts += [body, head]
            for k in (-1, 1):
                horn = cone("garg_horn_%s_%s_%s" % (sign, y, k), 0.07, 0.5,
                            loc=(sign * 8.1, y + k * 0.16, 31.6), sides=6,
                            rot=(math.radians(-20) * k, math.radians(20) * sign, 0),
                            color="M_Stone_Gothic")
                parts.append(horn)
            wing = cube("garg_wing_%s_%s" % (sign, y), (1.2, 0.08, 0.9),
                        loc=(sign * 6.9, y + 0.75, 31.3),
                        rot=(math.radians(18), 0, 0), color="M_Stone_Gothic")
            parts.append(wing)
    return parts


# ---------------------------------------------------------------- 9 stairs

def _stairs():
    parts = []
    for i in range(6):
        height = 1.8 - 0.3 * i
        step = cube("step_%d" % i, (20, 1.0, height),
                    loc=(0, -0.5 - i, height / 2.0), color="M_Flagstone")
        bevel(step, 0.02)
        parts.append(step)
    return parts


# ---------------------------------------------------------------- 10 banners

def _banner(name, width, height, loc, rot, axis='Y'):
    flag = plane(name, width, height, loc=loc, rot=rot, color="M_Rune_Red")
    divide_face(flag, 3)
    bm = bmesh.new()
    bm.from_mesh(flag.data)
    for v in bm.verts:
        if axis == 'Y':
            v.co.y += math.sin(v.co.x * 2.2) * 0.08
        else:
            v.co.x += math.sin(v.co.y * 2.2) * 0.08
    bm.to_mesh(flag.data)
    bm.free()
    solidify(flag, 0.02)
    return flag


def _banners():
    parts = []
    # two in front of the facade between the towers
    for sign in (-1, 1):
        parts.append(_banner("banner_front_%s" % sign, 1.5, 5.0,
                             (sign * 2.4, FACADE_Y - 0.08, 13.0),
                             (math.radians(90), 0, 0), axis='Y'))
    # two hanging on the outside faces of the towers
    for sign in (-1, 1):
        parts.append(_banner("banner_side_%s" % sign, 1.5, 5.0,
                             (sign * 10.08, 1.0, 9.0),
                             (math.radians(90), 0, math.radians(90)), axis='X'))
    return parts


# ---------------------------------------------------------------- combine

def _combine(parts):
    flat = []
    for item in parts:
        if isinstance(item, list):
            flat.extend(item)
        else:
            flat.append(item)
    col = collection("CATHEDRAL")
    for obj in flat:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)

    for obj in flat:
        apply_mods(obj)

    bpy.ops.object.select_all(action='DESELECT')
    copies = []
    for obj in flat:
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
    # origin at the centre of the front step (outer step centre is at y = -5.5)
    joined.data.transform(Matrix.Translation((0, 5.5, 0)))
    if tris(joined) > 25000:
        decimate(joined, 25000.0 / float(tris(joined)))
    apply_mods(joined)
    uv_smart(joined)
    box = add_ucx(joined, "SM_Cathedral")
    export_fbx(joined, "SM_Cathedral", extra=[box])
    print("SM_Cathedral             tris=%5d" % tris(joined))
    bpy.data.objects.remove(box, do_unlink=True)
    bpy.data.objects.remove(joined, do_unlink=True)
