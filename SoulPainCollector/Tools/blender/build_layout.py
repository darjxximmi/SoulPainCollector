"""Build the Greel level layout in Blender from the 46 kit assets.

Positions come from the reference layout image: image pixels map to metres at
0.18 m per pixel, with the image centre at the world origin.

X = -(px - 800) * 0.18   (west positive, so the render is not mirrored)
Y = (py - 450) * 0.18    (south)

Assets keep their 1 m = 1 unit scale, and their pivot sits on the ground.
"""

import bpy
import math
import random
from mathutils import Euler, Matrix, Vector

LEVEL = "LEVEL"
SCALE = 0.18
random.seed(7)


# ---------------------------------------------------------------- helpers

def P(px, py):
    return (-(px - 800.0) * SCALE, (py - 450.0) * SCALE)


def level_collection():
    col = bpy.data.collections.get(LEVEL)
    if col is None:
        col = bpy.data.collections.new(LEVEL)
        bpy.context.scene.collection.children.link(col)
    return col


def clear_level():
    col = bpy.data.collections.get(LEVEL)
    if col is not None:
        for obj in list(col.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(col)
    for obj in list(bpy.data.objects):
        if obj.name.startswith(("chk_cam", "chk_sun", "chk_fill")):
            bpy.data.objects.remove(obj, do_unlink=True)
    return level_collection()


def put(col, name, asset_name, px, py, z=0.0, yaw=0.0, scale=1.0, pitch=0.0):
    src = bpy.data.objects.get(asset_name)
    if src is None:
        print("NO ASSET", asset_name)
        return None
    obj = bpy.data.objects.new(name, src.data)
    col.objects.link(obj)
    x, y = P(px, py)
    obj.location = (x, y, z)
    obj.rotation_euler = Euler((math.radians(pitch), 0.0, math.radians(yaw)), 'XYZ')
    if isinstance(scale, (tuple, list)):
        obj.scale = scale
    else:
        obj.scale = (scale, scale, scale)
    return obj


def put_at(col, name, asset_name, x, y, z=0.0, yaw=0.0, scale=1.0):
    src = bpy.data.objects.get(asset_name)
    if src is None:
        print("NO ASSET", asset_name)
        return None
    obj = bpy.data.objects.new(name, src.data)
    col.objects.link(obj)
    obj.location = (x, y, z)
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(yaw)), 'XYZ')
    obj.scale = (scale, scale, scale) if not isinstance(scale, (tuple, list)) else scale
    return obj


# ---------------------------------------------------------------- ground

def build_ground(col):
    mat = bpy.data.materials.get("M_Dirt_Road")
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, -0.02))
    plane = bpy.context.object
    plane.name = "GROUND"
    plane.scale = (320.0, 190.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        plane.data.materials.append(mat)
    for c in list(plane.users_collection):
        c.objects.unlink(plane)
    col.objects.link(plane)


def rock(col, x, y, r, h, seed):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=r * 0.55,
                                    depth=h, location=(x, y, h * 0.42))
    obj = bpy.context.object
    obj.name = "ROCK_%d" % seed
    obj.rotation_euler = Euler((math.radians(random.uniform(-6, 6)),
                                math.radians(random.uniform(-6, 6)),
                                math.radians(random.uniform(0, 360))), 'XYZ')
    mat = bpy.data.materials.get("M_Stone_Gothic")
    if mat:
        obj.data.materials.append(mat)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def build_rocks(col):
    seed = 0
    # bottom-left cliff corner
    for i in range(16):
        seed += 1
        x = random.uniform(-152, -100)
        y = random.uniform(48, 90)
        rock(col, x, y, random.uniform(6, 12), random.uniform(8, 18), seed)
    # left edge
    for i in range(12):
        seed += 1
        x = random.uniform(-155, -138)
        y = random.uniform(-60, 40)
        rock(col, x, y, random.uniform(5, 10), random.uniform(7, 16), seed)
    # top edge
    for i in range(14):
        seed += 1
        x = random.uniform(-130, 130)
        y = random.uniform(-96, -84)
        rock(col, x, y, random.uniform(6, 12), random.uniform(8, 18), seed)
    # right edge
    for i in range(10):
        seed += 1
        x = random.uniform(134, 155)
        y = random.uniform(-55, 55)
        rock(col, x, y, random.uniform(5, 11), random.uniform(8, 17), seed)
    # scattered boulders
    for x, y, r in ((-70, 60, 5), (40, 74, 6), (95, 55, 5), (-30, -55, 5),
                    (70, -50, 4), (-100, 10, 5), (120, 20, 5), (20, 62, 4)):
        seed += 1
        rock(col, x, y, r, r * 1.6, seed)


# ---------------------------------------------------------------- road

def road_points(px_points, step=7.2):
    pts = [P(*p) for p in px_points]
    out = []
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        if length < 1e-4:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        count = max(1, int(length / step))
        for k in range(count):
            t = k / float(count)
            out.append((ax + dx * t, ay + dy * t, yaw))
    out.append((pts[-1][0], pts[-1][1], out[-1][2] if out else 0.0))
    return out


def build_road(col, tag, px_points):
    tiles = road_points(px_points)
    for i, (x, y, yaw) in enumerate(tiles):
        put_at(col, "ROAD_%s_%03d" % (tag, i), "SM_Road_Straight_8m", x, y, 0.0, yaw)
    return tiles


def fence_side(col, tag, tiles, offset, every=1):
    import math as m
    for i, (x, y, yaw) in enumerate(tiles):
        if i % every:
            continue
        rad = m.radians(yaw)
        nx, ny = -m.sin(rad) * offset, m.cos(rad) * offset
        put_at(col, "FENCE_%s_%03d" % (tag, i), "SM_Fence_Rail_4m", x + nx, y + ny, 0.0, yaw)


def lamp_side(col, tag, tiles, offset, every=5):
    import math as m
    for i, (x, y, yaw) in enumerate(tiles):
        if i % every:
            continue
        rad = m.radians(yaw)
        nx, ny = -m.sin(rad) * offset, m.cos(rad) * offset
        put_at(col, "LAMP_%s_%03d" % (tag, i), "SM_Lamp_Post", x + nx, y + ny, 0.0, yaw + 90)


ROAD_A = [(0, 352), (150, 345), (300, 338), (450, 330), (560, 318), (640, 300),
          (700, 282), (780, 262), (860, 252), (950, 245), (1040, 232), (1130, 222),
          (1230, 215), (1330, 215), (1400, 235), (1430, 280), (1435, 340), (1415, 400),
          (1370, 445), (1320, 480), (1270, 505)]

ROAD_B = [(640, 300), (615, 370), (620, 440), (660, 505), (720, 560), (790, 605),
          (870, 640), (960, 668), (1050, 690)]

ROAD_C = [(1040, 232), (1000, 190), (985, 150), (995, 115)]


# ---------------------------------------------------------------- town

TOWN = [
    ("Saloon_A", 150, 250, 1.85),
    ("Shop_B", 305, 232, 1.75),
    ("Workshop_C", 425, 242, 1.7),
    ("Saloon_A", 550, 224, 1.7),
    ("Shop_B", 672, 240, 1.7),
    ("Workshop_C", 795, 212, 1.8),
    ("Saloon_A", 912, 236, 1.7),
]


BACK_TOWN = [
    ("Shop_B", 232, 150, 1.6),
    ("Saloon_A", 372, 140, 1.7),
    ("Workshop_C", 512, 148, 1.55),
    ("Shop_B", 652, 132, 1.6),
    ("Workshop_C", 792, 140, 1.65),
    ("Saloon_A", 940, 160, 1.5),
]


def facade_light(col, name, px, py, energy=560.0):
    x, y = P(px, py)
    add_light(col, name, 'POINT', (x, y, 5.0), energy, (1.0, 0.62, 0.32), 1.2, 26.0)


def build_town(col):
    for i, (kind, px, py, s) in enumerate(TOWN):
        put(col, "TOWN_%02d_%s" % (i, kind), "SM_Town_%s" % kind, px, py, 0.0, 180.0, s)
        facade_light(col, "L_FACADE_%d" % i, px, py + 78)
    for i, (kind, px, py, s) in enumerate(BACK_TOWN):
        put(col, "TOWN_B%02d_%s" % (i, kind), "SM_Town_%s" % kind, px, py, 0.0, 180.0, s)
    for i, px in enumerate((240, 470, 720, 880)):
        put(col, "AWNING_SHOP_%d" % i, "SM_Awning", px, 266, 0.2, 0.0, 1.4)
    put(col, "TOWN_Tower", "SM_Town_Tower_D", 700, 128, 0.0, 180.0, 2.0)
    put(col, "TOWN_WaterTower", "SM_WaterTower", 120, 140, 0.0, 0.0, 1.8)
    # boardwalk in front of the shops
    for i in range(42):
        x = -142.0 + i * 3.85
        put_at(col, "BOARD_%02d" % i, "SM_Boardwalk_4m", x, P(0, 288)[1], 0.12, 0.0)
    # signs and billboards
    put(col, "SIGN_Bull", "SM_NeonSign_Bull", 168, 272, 0.0, 0.0, 1.0)
    put(col, "SIGN_Bull2", "SM_NeonSign_Bull", 905, 262, 0.0, 0.0, 1.0)
    put(col, "HOLO_1", "SM_HoloBillboard", 318, 196, 7.0, 0.0, 1.0)
    put(col, "HOLO_2", "SM_HoloBillboard", 612, 200, 7.0, 0.0, 1.0)
    put(col, "HOLO_3", "SM_HoloBillboard", 790, 176, 9.0, 0.0, 1.0)
    put(col, "SATDISH", "SM_SatDish", 728, 118, 15.0, 25.0, 1.0)
    # street furniture
    for i, px in enumerate((110, 250, 385, 520, 660, 800, 930)):
        put(col, "LAMP_STREET_%d" % i, "SM_Lamp_Post", px, 282, 0.12, 0.0, 1.0)
    for i, (px, py, yaw) in enumerate(((240, 300, 10), (450, 292, -8), (690, 286, 12), (860, 300, -6))):
        put(col, "CABLE_%d" % i, "SM_CableBundle", px, py, 0.0, yaw, 1.0)
    put(col, "WAGON_STREET", "SM_Wagon", 762, 300, 0.0, -18.0, 1.0)
    put(col, "CRATE_1", "SM_Crate", 95, 300, 0.0, 20.0, 1.0)
    put(col, "CRATE_2", "SM_Crate", 120, 296, 0.0, -15.0, 1.0)
    put(col, "BARREL_1", "SM_BurnBarrel", 960, 290, 0.0, 0.0, 1.0)
    put(col, "WATCHTOWER", "SM_WatchTower", 300, 345, 0.0, 0.0, 1.0)


# ---------------------------------------------------------------- zones

def build_zones(col):
    put(col, "ZONE_A", "SM_Zone_Base", 655, 292, 0.0, 0.0, 1.0)
    put(col, "ZONE_B", "SM_Zone_Base", 410, 378, 0.0, 0.0, 1.0)

    put(col, "ZONE_A_ALTAR", "SM_Altar", 655, 292, 0.0, 0.0, 1.0)
    for i, ang in enumerate((30, 140, 250)):
        x = P(655, 292)[0] + math.cos(math.radians(ang)) * 9.5
        y = P(655, 292)[1] + math.sin(math.radians(ang)) * 9.5
        put_at(col, "ZONE_A_BRAZIER_%d" % i, "SM_Brazier", x, y, 0.0, ang + 90)
    put(col, "ZONE_A_CRATE", "SM_Crate", 665, 315, 0.0, 12.0, 1.0)

    put(col, "ZONE_B_WAGON", "SM_Wagon", 398, 372, 0.0, 205.0, 1.0)
    put(col, "ZONE_B_BRAZIER", "SM_Brazier", 430, 392, 0.0, 0.0, 1.0)
    put(col, "ZONE_B_BARRIER", "SM_Barricade_Scrap", 380, 398, 0.0, 40.0, 1.0)

    put(col, "SHRINE", "SM_Shrine_Arch", 1000, 350, 0.0, 0.0, 1.0)
    for i, (px, py, s) in enumerate(((978, 355, 1.0), (1022, 352, 0.9), (1000, 372, 1.2))):
        put(col, "SHRINE_CRYSTAL_%d" % i, "SM_Crystal_Cluster", px, py, 0.0, 20.0 * i, s)
    put(col, "SHRINE_LIGHT", "SM_Floodlight", 1000, 330, 0.0, 180.0, 0.8)


# ---------------------------------------------------------------- bazaar

def build_bazaar(col):
    cx, cy = P(1180, 230)
    put(col, "BAZAAR_FLOOR", "SM_Bazaar_Floor", 1180, 230, 0.0, 0.0, 1.0)
    put(col, "BAZAAR_WELL", "SM_Well_Center", 1180, 232, 0.0, 0.0, 1.0)
    for i in range(8):
        ang = i * 45.0
        rad = math.radians(ang)
        x = cx + math.cos(rad) * 14.0
        y = cy + math.sin(rad) * 14.0
        put_at(col, "STALL_%02d" % i, "SM_Stall_Tent", x, y, 0.0, ang + 90, 1.8)
        add_light(col, "L_STALL_%02d" % i, 'POINT', (x, y, 2.6), 170.0, (1.0, 0.60, 0.30), 0.9, 14.0)
        x2 = cx + math.cos(rad) * 10.6
        y2 = cy + math.sin(rad) * 10.6
        put_at(col, "GOODS_%02d" % i, "SM_Stall_Goods", x2, y2, 0.0, ang + 90)
        if i % 2 == 0:
            x3 = cx + math.cos(rad) * 17.5
            y3 = cy + math.sin(rad) * 17.5
            put_at(col, "AWNG_%02d" % i, "SM_Awning", x3, y3, 0.0, ang + 90)
    for i, ang in enumerate((20, 110, 200, 290)):
        rad = math.radians(ang)
        put_at(col, "LANTERN_%02d" % i, "SM_Lantern",
               cx + math.cos(rad) * 8.0, cy + math.sin(rad) * 8.0, 0.0, ang)
    for i in range(4):
        ang = i * 45.0
        rad = math.radians(ang)
        put_at(col, "STRINGS_%02d" % i, "SM_StringLights",
               cx + math.cos(rad) * 6.0, cy + math.sin(rad) * 6.0, 5.2, ang, 1.0)
    put(col, "BAZAAR_CRATE_1", "SM_Crate", 1120, 285, 0.0, 15.0, 1.0)
    put(col, "BAZAAR_CRATE_2", "SM_Crate", 1135, 292, 0.0, -25.0, 1.0)
    put(col, "BAZAAR_BARREL_1", "SM_BurnBarrel", 1250, 200, 0.0, 0.0, 1.0)
    put(col, "BAZAAR_BARREL_2", "SM_BurnBarrel", 1105, 205, 0.0, 0.0, 1.0)


# ---------------------------------------------------------------- arena

def build_arena(col):
    cx, cy = P(1000, 92)
    put(col, "ARENA_FLOOR", "SM_Arena_Floor", 1000, 92, 0.0, 0.0, 1.0)
    for i in range(8):
        ang = i * 45.0
        rad = math.radians(ang)
        put_at(col, "ARENA_PILLAR_%02d" % i, "SM_Arena_Pillar",
               cx + math.cos(rad) * 10.5, cy + math.sin(rad) * 10.5, 0.0, ang + 90)
    for i in range(16):
        ang = i * 22.5
        rad = math.radians(ang)
        put_at(col, "ARENA_FENCE_%02d" % i, "SM_Fence_Rail_4m",
               cx + math.cos(rad) * 11.4, cy + math.sin(rad) * 11.4, 0.0, ang + 90)
    put(col, "ARENA_GATE", "SM_Gate_Broken", 1000, 38, 0.0, 0.0, 1.1)
    put(col, "ARENA_FLOOD_1", "SM_Floodlight", 962, 62, 0.0, 160.0, 1.0)
    put(col, "ARENA_FLOOD_2", "SM_Floodlight", 1038, 62, 0.0, 200.0, 1.0)
    for i, ang in enumerate((135, 225)):
        rad = math.radians(ang)
        put_at(col, "ARENA_BRAZIER_%d" % i, "SM_Brazier",
               cx + math.cos(rad) * 13.0, cy + math.sin(rad) * 13.0, 0.0, ang)
    put(col, "ARENA_BAG_1", "SM_Sandbag_Wall", 970, 108, 0.0, 20.0, 1.0)
    put(col, "ARENA_BAG_2", "SM_Sandbag_Wall", 1030, 108, 0.0, -20.0, 1.0)


# ---------------------------------------------------------------- cathedral

def park_cathedral_pieces():
    """Move the 108 source pieces far off the map so they do not sit on it."""
    pieces = [o for o in bpy.data.collections["CATHEDRAL"].objects if o.type == 'MESH']
    for i, obj in enumerate(pieces):
        obj.location = (420.0 + (i % 8) * 26.0, 320.0 + (i // 8) * 26.0, 0.0)


def build_joined_cathedral(col):
    pieces = [o for o in bpy.data.collections["CATHEDRAL"].objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    copies = []
    for src in pieces:
        dup = src.copy()
        dup.data = src.data.copy()
        bpy.context.scene.collection.objects.link(dup)
        copies.append(dup)
    for dup in copies:
        dup.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = "CATHEDRAL_JOINED"
    joined.parent = None
    joined.hide_render = False
    joined.hide_viewport = False
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pts = [v.co for v in joined.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = Vector(((lo.x + hi.x) / 2.0, (lo.y + hi.y) / 2.0, lo.z))
    joined.data.transform(Matrix.Translation(-centre))
    joined.location = (0, 0, 0)
    for c in list(joined.users_collection):
        c.objects.unlink(joined)
    col.objects.link(joined)
    return joined


def build_cathedral(col):
    joined = build_joined_cathedral(col)
    x, y = P(1255, 552)
    joined.location = (x, y, 0.0)
    joined.rotation_euler = Euler((0, 0, math.radians(180.0)), 'XYZ')

    put(col, "KNIGHT_L", "SM_Statue_Knight", 1218, 606, 0.0, 180.0, 1.15)
    put(col, "KNIGHT_R", "SM_Statue_Knight", 1296, 606, 0.0, 180.0, 1.15)
    put(col, "CATH_RITUAL", "SM_Ritual_Circle", 1215, 690, 0.02, 0.0, 1.0)

    for i in range(10):
        ang = i * 36.0
        rad = math.radians(ang)
        px = 1215 + math.cos(rad) * 152
        py = 690 + math.sin(rad) * 152
        if py > 830:
            continue
        put(col, "CATH_WALL_%02d" % i, "SM_Arena_Wall_4m", px, py, 0.0, ang + 90, 1.0)

    for i, ang in enumerate((200, 240, 300, 340, 20, 60, 120, 160)):
        rad = math.radians(ang)
        px = 1215 + math.cos(rad) * 118
        py = 690 + math.sin(rad) * 118
        if py > 820:
            continue
        put(col, "CATH_BRAZIER_%d" % i, "SM_Brazier", px, py, 0.0, ang)

    for i, (px, py, yaw) in enumerate(((1130, 640, 20), (1160, 760, -10), (1290, 780, 15), (1180, 600, 0))):
        put(col, "CATH_PILLAR_%d" % i, "SM_Pillar_Broken", px, py, 0.0, yaw, 1.0)

    put(col, "CATH_CRATE_1", "SM_Crate", 1110, 720, 0.0, 20.0, 1.0)
    put(col, "CATH_CRATE_2", "SM_Crate", 1125, 735, 0.0, -10.0, 1.0)
    put(col, "CATH_BARRIER", "SM_Barricade_Scrap", 1330, 700, 0.0, 70.0, 1.0)


# ---------------------------------------------------------------- crystals

TREES = [(232, 600, 1.1), (300, 520, 1.0), (378, 572, 1.15), (470, 512, 0.95),
         (520, 622, 1.05), (150, 482, 0.9), (250, 700, 1.1), (340, 660, 1.0),
         (828, 522, 1.05), (862, 458, 0.95), (934, 542, 1.1), (1004, 500, 0.9),
         (1078, 472, 1.0), (1142, 524, 0.95), (60, 560, 1.0), (430, 730, 1.05)]


def build_crystals(col):
    for i, (px, py, s) in enumerate(TREES):
        kind = "SM_CrystalTree_A" if i % 2 == 0 else "SM_CrystalTree_B"
        put(col, "TREE_%02d" % i, kind, px, py, 0.0, (i * 37) % 360, s * 2.5)

    spots = [(190, 640), (270, 560), (330, 620), (400, 660), (455, 580), (500, 700),
             (560, 650), (120, 620), (210, 760), (290, 780), (370, 720), (450, 780),
             (590, 560), (620, 640), (700, 600), (760, 660), (800, 600), (860, 620),
             (900, 560), (940, 620), (990, 580), (1040, 620), (1100, 600), (1150, 640),
             (700, 720), (760, 760), (830, 720), (890, 780), (960, 740), (1020, 780),
             (60, 700), (100, 760)]
    for i, (px, py) in enumerate(spots):
        s = random.uniform(0.65, 1.5)
        kind = "SM_Crystal_Cluster" if i % 3 else "SM_Crystal_Shard"
        put(col, "CRYS_%02d" % i, kind, px, py, 0.0, random.uniform(0, 360), s)

    # crystals around the shrine and the cathedral court
    for i, (px, py) in enumerate(((950, 330), (1050, 330), (1130, 900), (1310, 900), (1080, 860))):
        put(col, "CRYS_EDGE_%d" % i, "SM_Crystal_Cluster", px, py, 0.0, i * 40, 1.1)


# ---------------------------------------------------------------- lights

def add_light(col, name, kind, loc, energy, color, size=0.5, radius=None):
    data = bpy.data.lights.new(name, type=kind)
    data.energy = energy * 2.2
    data.color = color
    if kind == 'POINT':
        data.shadow_soft_size = size
        if radius is not None:
            data.use_custom_distance = True
            data.cutoff_distance = radius
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    col.objects.link(obj)
    return obj


def build_lights(col):
    sun = bpy.data.lights.new("MOON", type='SUN')
    sun.energy = 5.0
    sun.color = (0.55, 0.62, 1.0)
    sun.angle = math.radians(3.0)
    sun_obj = bpy.data.objects.new("MOON", sun)
    sun_obj.rotation_euler = Euler((math.radians(58), 0, math.radians(35)), 'XYZ')
    col.objects.link(sun_obj)

    warm = (1.0, 0.55, 0.22)
    red = (1.0, 0.12, 0.16)
    violet = (0.55, 0.25, 1.0)
    cyan = (0.3, 0.85, 1.0)

    # town lamps
    for i, px in enumerate((110, 250, 385, 520, 660, 800, 930)):
        x, y = P(px, 282)
        add_light(col, "L_WARM_%d" % i, 'POINT', (x, y, 5.4), 800.0, warm, 0.8, 34.0)
    # bazaar
    bx, by = P(1180, 230)
    for i in range(8):
        ang = math.radians(i * 45 + 22)
        add_light(col, "L_BAZAAR_%d" % i, 'POINT',
                  (bx + math.cos(ang) * 14.0, by + math.sin(ang) * 14.0, 3.4),
                  260.0, warm, 0.8, 22.0)
    # arena
    ax, ay = P(1000, 92)
    add_light(col, "L_ARENA_A", 'POINT', (ax - 12, ay - 12, 7.0), 900.0, (0.75, 0.85, 1.0), 1.2, 40.0)
    add_light(col, "L_ARENA_B", 'POINT', (ax + 12, ay - 12, 7.0), 900.0, (0.75, 0.85, 1.0), 1.2, 40.0)
    add_light(col, "L_ARENA_FIRE", 'POINT', (ax, ay, 2.0), 500.0, warm, 1.0, 25.0)
    # cathedral
    cx, cy = P(1255, 552)
    add_light(col, "L_CATH_FACADE", 'POINT', (cx, cy - 10, 10.0), 1600.0, red, 2.0, 55.0)
    add_light(col, "L_CATH_RITUAL", 'POINT', (P(1215, 690)[0], P(1215, 690)[1], 2.4), 1400.0, red, 3.0, 45.0)
    for i in range(4):
        ang = math.radians(200 + i * 47)
        add_light(col, "L_CATH_FIRE_%d" % i, 'POINT',
                  (P(1215, 690)[0] + math.cos(ang) * 21, P(1215, 690)[1] + math.sin(ang) * 21, 2.2),
                  320.0, warm, 0.8, 20.0)
    # zones
    zx, zy = P(655, 292)
    add_light(col, "L_ZONE_A", 'POINT', (zx, zy, 2.0), 500.0, red, 1.2, 26.0)
    zx, zy = P(410, 378)
    add_light(col, "L_ZONE_B", 'POINT', (zx, zy, 2.0), 450.0, red, 1.2, 24.0)
    # crystals
    for i, (px, py, _s) in enumerate(TREES):
        x, y = P(px, py)
        add_light(col, "L_TREE_%02d" % i, 'POINT', (x, y, 3.2), 180.0,
                  violet if i % 3 else cyan, 1.2, 20.0)
    # shrine glow
    add_light(col, "L_SHRINE", 'POINT', (P(1000, 350)[0], P(1000, 350)[1], 3.0), 500.0, violet, 1.5, 25.0)


# ---------------------------------------------------------------- world + camera

def build_world():
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("GreelWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.032, 0.020, 0.060, 1.0)
        bg.inputs[1].default_value = 3.0


def build_camera(col):
    cam_data = bpy.data.cameras.new("LEVEL_CAM")
    cam_data.lens = 34.0
    cam = bpy.data.objects.new("LEVEL_CAM", cam_data)
    cam.location = (P(800, 1330)[0], P(800, 1330)[1], 190.0)
    target = Vector((P(800, 380)[0], P(800, 380)[1], -2.0))
    direction = target - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


# ---------------------------------------------------------------- build

def fix_level_objects(col):
    """Show everything and fill empty material slots."""
    for obj in col.objects:
        obj.hide_render = False
        obj.hide_viewport = False
        if obj.type != 'MESH':
            continue
        slots = obj.data.materials
        first = next((m for m in slots if m), None)
        if first is None:
            continue
        for i, mat in enumerate(slots):
            if mat is None:
                slots[i] = first


def hide_source_collections():
    """Keep the asset source collections out of the render."""
    for c in bpy.data.collections:
        if c.name != "LEVEL":
            c.hide_render = True


def build():
    col = clear_level()
    park_cathedral_pieces()
    hide_source_collections()
    build_ground(col)
    build_rocks(col)

    tiles_a = build_road(col, "A", ROAD_A)
    tiles_b = build_road(col, "B", ROAD_B)
    build_road(col, "C", ROAD_C)
    fence_side(col, "A", tiles_a, 4.6)
    fence_side(col, "B", tiles_b, 4.6)
    lamp_side(col, "A", tiles_a, -4.4, 6)
    lamp_side(col, "B", tiles_b, -4.4, 6)

    build_town(col)
    build_zones(col)
    build_bazaar(col)
    build_arena(col)
    build_cathedral(col)
    build_crystals(col)
    build_lights(col)
    build_world()
    build_camera(col)
    fix_level_objects(col)

    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0
    print("LEVEL_OBJECTS", len(col.objects))


def save_layout():
    bpy.ops.wm.save_as_mainfile(
        filepath=r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector\ArtSource\Greel\Greel_Layout.blend")
    print("SAVED_LAYOUT")


def render_preview(path=r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector\Saved\greel_layout.png",
                   res=(1600, 900), samples=24):
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    try:
        scene.eevee.taa_render_samples = samples
        scene.eevee.use_bloom = True
        scene.eevee.bloom_intensity = 0.06
    except Exception as exc:
        print("EEVEE_SETUP", exc)
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = path
    try:
        scene.view_settings.view_transform = 'AgX'
    except TypeError:
        scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = -0.2
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path)
