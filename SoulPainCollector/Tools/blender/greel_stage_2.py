"""Stage 2: crystal shards, clusters and the two crystal trees."""

import math
import random

random.seed(7)


def shard(name, r, h, color, loc=(0, 0, 0), tilt=(0, 0, 0), bevel_w=0.01):
    """Cylinder, 6 sides, top ring merged to a point, base at the object origin."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=h, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.data.transform(Matrix.Translation((0, 0, h / 2.0)))
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    top = [v for v in bm.verts if v.co.z > h * 0.45]
    bmesh.ops.pointmerge(bm, verts=top, merge_co=Vector((0, 0, h / 2.0)))
    bm.to_mesh(obj.data)
    bm.free()
    obj.location = loc
    obj.rotation_euler = tilt
    obj.data.materials.append(mat(color))
    bevel(obj, bevel_w)
    return obj


def crystal_color(index):
    return "M_Crystal_Violet" if index % 10 < 7 else "M_Crystal_Cyan"


# ---------------------------------------------------------------- shard

def _crystal_shard():
    obj = shard("SM_Crystal_Shard_body", 0.25, 1.2 * 3.0, "M_Crystal_Violet",
                tilt=(math.radians(12), math.radians(-18), 0))
    finish([obj], "SM_Crystal_Shard", "CRYSTALS", budget=1000)


# ---------------------------------------------------------------- cluster

def _crystal_cluster():
    parts = []
    fan = [(0.22, 1.5, 0.0, 0.0), (0.18, 1.2, 32.0, 9.0), (0.15, 0.95, -38.0, -12.0),
           (0.12, 0.7, 70.0, 26.0), (0.10, 0.55, -75.0, 30.0)]
    for i, (r, h, yaw, tilt) in enumerate(fan):
        parts.append(shard("cluster_%d" % i, r, h, crystal_color(i),
                           loc=(0.06 * i, 0.0, 0.0),
                           tilt=(math.radians(tilt), math.radians(tilt * 0.6), math.radians(yaw))))
    finish(parts, "SM_Crystal_Cluster", "CRYSTALS", budget=1000)


# ---------------------------------------------------------------- trunk

def tapered_trunk(name, r_base, r_top, height, sides=8, twist_deg=45.0, rings=8):
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        t = i / float(rings)
        radius = r_base + (r_top - r_base) * t
        phase = math.radians(twist_deg) * t
        ring = []
        for s in range(sides):
            a = 2.0 * math.pi * s / sides + phase
            ring.append(bm.verts.new((radius * math.cos(a), radius * math.sin(a), height * t)))
        loops.append(ring)
    for i in range(rings):
        for s in range(sides):
            a = loops[i][s]
            b = loops[i][(s + 1) % sides]
            c = loops[i + 1][(s + 1) % sides]
            d = loops[i + 1][s]
            bm.faces.new((a, b, c, d))
    bm.faces.new(tuple(reversed(loops[0])))
    bm.faces.new(tuple(loops[-1]))
    bm.normal_update()
    return mesh_from_bm(name, bm, "M_Wood_Weathered")


# ---------------------------------------------------------------- trees

def _tree(name, trunk_h, trunk_r, branches, per_branch, spread, color_shift=0):
    """Trunk, branches, and crystals that sit on the branch tips and the trunk top."""
    parts = []
    trunk = tapered_trunk(name + "_trunk", trunk_r, trunk_r * 0.43, trunk_h, sides=8,
                          twist_deg=45.0, rings=8)
    bevel(trunk)
    parts.append(trunk)

    branch_len = trunk_h * 0.55
    tips = []
    for i in range(branches):
        yaw = math.radians(-90.0 + i * (360.0 / branches))
        branch = cyl("branch_%d" % i, 0.12, branch_len, sides=8,
                     color="M_Wood_Weathered")
        branch.data.transform(Matrix.Translation((0, 0, branch_len / 2.0)))
        base = Vector((0, 0, trunk_h * 0.62))
        lean = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(40.0), 4, 'Y')
        branch.location = base
        branch.rotation_euler = lean.to_euler()
        bevel(branch)
        parts.append(branch)
        tips.append((base + lean.to_3x3() @ Vector((0, 0, branch_len)), yaw))

    index = 0
    for tip, yaw in tips:
        for k in range(per_branch):
            offset = Matrix.Rotation(yaw, 4, 'Z') @ Vector((random.uniform(-0.18, 0.18),
                                                          random.uniform(-0.18, 0.18),
                                                          random.uniform(-0.2, 0.12)))
            tilt = (Matrix.Rotation(yaw, 4, 'Z')
                    @ Matrix.Rotation(math.radians(random.uniform(12.0, 32.0)), 4, 'Y'))
            parts.append(shard("crystal_%d" % index,
                               random.uniform(0.12, 0.22), random.uniform(0.9, 1.8),
                               crystal_color(index + color_shift),
                               loc=tip + offset, tilt=tilt.to_euler()))
            index += 1
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0
        parts.append(shard("crystal_top_%d" % k, random.uniform(0.14, 0.2),
                           random.uniform(1.2, 1.9), crystal_color(index + color_shift),
                           loc=(math.cos(ang) * spread * 0.25, math.sin(ang) * spread * 0.25,
                                trunk_h - 0.15),
                           tilt=(math.radians(10), math.radians(10), ang)))
        index += 1
    return parts


def _crystal_tree_a():
    parts = _tree("A", 4.0, 0.35, 3, 2, spread=1.9)
    finish(parts, "SM_CrystalTree_A", "CRYSTALS", budget=1000)


def rebuild_tree_a():
    remove_asset("SM_CrystalTree_A")
    _crystal_tree_a()
    save()
    report()


def rebuild_tree_b():
    remove_asset("SM_CrystalTree_B")
    _crystal_tree_b()
    save()
    report()


def _crystal_tree_b():
    parts = _tree("B", 2.5, 0.4, 4, 2, spread=2.8, color_shift=3)
    finish(parts, "SM_CrystalTree_B", "CRYSTALS", budget=1200)


def stage_2():
    ensure_dirs()
    _crystal_shard()
    _crystal_cluster()
    _crystal_tree_a()
    _crystal_tree_b()
    save()
    report()
