"""Terrain, cliffs, boulders and crystal scatter for the Greel scene.

Cliff bands, tree spots and crystal spots come from build_layout.py, which
placed them from the concept map. Scatter adds density on top of those.
"""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import core
from .core import P, box, prism, sphere, disc, ribbon, place, mats, rnd, point_light

KEEP_OUT = []


def reserve(x, y, r):
    KEEP_OUT.append((x, y, r))


def reserved_px(px, py, r):
    x, y = P(px, py)
    reserve(x, y, r)


def blocked(x, y, pad=0.0):
    for (kx, ky, kr) in KEEP_OUT:
        if (x - kx) ** 2 + (y - ky) ** 2 < (kr + pad) ** 2:
            return True
    return False


# --------------------------------------------------------------------- ground

def build_ground(col):
    nx, ny = 190, 130
    w, h = 760.0, 560.0
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -w / 2 + w * i / nx
            y = -h / 2 + h * j / ny
            n1 = math.sin(x * 0.10) * math.cos(y * 0.12)
            n2 = math.sin(x * 0.34 + 1.7) * math.cos(y * 0.27 + 0.4)
            n3 = math.sin(x * 0.79 - 0.5) * math.sin(y * 0.71 + 1.1)
            verts.append((x, y, 0.20 * n1 + 0.075 * n2 + 0.03 * n3))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("GROUND")
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mats("M_Ground_Dirt"))
    obj = bpy.data.objects.new("GROUND", me)
    col.objects.link(obj)
    for p in me.polygons:
        p.use_smooth = True
    return obj


# --------------------------------------------------------------------- cliffs

def _rock_verts(seed, size=1.0, rough=0.34, segs=9, rings=6):
    rr = random.Random(seed)
    verts, faces = [], []
    for i in range(rings + 1):
        phi = math.pi * i / rings
        for j in range(segs):
            th = 2 * math.pi * j / segs
            k = 1.0 + rr.uniform(-rough, rough)
            r = size * k
            verts.append((r * math.sin(phi) * math.cos(th),
                          r * math.sin(phi) * math.sin(th) * 0.85,
                          r * math.cos(phi) * 0.75 + size * 0.4))
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    return verts, faces


def rock(col, x, y, size, seed, z=0.0, squash=1.0, mat="M_Rock", rot=None, name=None):
    rr = random.Random(seed * 977 + 13)
    verts, faces = _rock_verts(seed, size)
    me = bpy.data.meshes.new(name or ("ROCK_%d" % seed))
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mats(mat))
    obj = bpy.data.objects.new(name or ("ROCK_%d" % seed), me)
    obj.location = (x, y, z)
    obj.scale = (1.0, 1.0, squash)
    obj.rotation_euler = Euler((rr.uniform(-0.1, 0.1), rr.uniform(-0.1, 0.1),
                                rr.uniform(0, math.tau) if rot is None else rot), 'XYZ')
    for p in me.polygons:
        p.use_smooth = True
    col.objects.link(obj)
    return obj


def cliff_band(col, x0, x1, y0, y1, count, seed, hmin=6.0, hmax=17.0, rmin=5.0, rmax=12.0):
    rr = random.Random(seed)
    for i in range(count):
        x = rr.uniform(x0, x1)
        y = rr.uniform(y0, y1)
        r = rr.uniform(rmin, rmax)
        h = rr.uniform(hmin, hmax)
        # a chunky stacked mesa rather than a cone
        base = box("MESA_%d_%d" % (seed, i), (r * 1.7, r * 1.5, h * 0.62), col,
                   (x, y, h * 0.18), (0, 0, rr.uniform(0, 3.1)), mats("M_Rock_Cliff"),
                   bevel=r * 0.18)
        cap = box("MESACAP_%d_%d" % (seed, i), (r * 1.25, r * 1.1, h * 0.45), col,
                  (x + rr.uniform(-1, 1), y + rr.uniform(-1, 1), h * 0.58),
                  (0, 0, rr.uniform(0, 3.1)), mats("M_Rock_Cliff"), bevel=r * 0.2)
        if r > 7.5:
            box("MESATOP_%d_%d" % (seed, i), (r * 0.7, r * 0.6, h * 0.22), col,
                (x + rr.uniform(-1.5, 1.5), y + rr.uniform(-1.5, 1.5), h * 0.78),
                (0, 0, rr.uniform(0, 3.1)), mats("M_Rock_Cliff"), bevel=r * 0.16)


def build_cliffs(col):
    # the four rims, matching the rock bands in build_layout.py
    cliff_band(col, -158, -102, 46, 92, 15, 101, 8, 19, 6, 12)
    cliff_band(col, -160, -136, -62, 46, 11, 102, 7, 16, 5, 11)
    cliff_band(col, -132, 132, -100, -83, 15, 103, 7, 18, 6, 12)
    cliff_band(col, 134, 160, -58, 58, 10, 104, 7, 17, 5, 11)
    # interior mesas that frame the zones
    cliff_band(col, -96, -34, 62, 88, 5, 105, 5, 10, 4, 7)
    cliff_band(col, 36, 92, 70, 94, 4, 106, 5, 10, 4, 7)
    cliff_band(col, -46, 8, -78, -56, 4, 107, 4, 8, 3, 6)
    # distant ridges that close the horizon, well outside the playable area
    cliff_band(col, -250, 250, -268, -214, 14, 201, 10, 26, 10, 20)
    cliff_band(col, -330, -270, -230, 230, 10, 202, 9, 24, 10, 18)
    cliff_band(col, 270, 330, -230, 230, 10, 203, 9, 24, 10, 18)
    cliff_band(col, -250, 250, 226, 268, 8, 204, 9, 22, 10, 18)


def build_boulders(col, seed=200):
    rr = random.Random(seed)
    spots = [(-70, 60, 5), (40, 74, 6), (95, 55, 5), (-30, -55, 5),
             (70, -50, 4), (-100, 10, 5), (120, 20, 5), (20, 62, 4),
             (-118, -30, 4.5), (108, -12, 3.6), (-20, 84, 4), (56, -66, 3.4)]
    for i, (x, y, s) in enumerate(spots):
        rock(col, x + rr.uniform(-1.2, 1.2), y + rr.uniform(-1.2, 1.2), s, seed + i,
             z=-0.2, squash=rr.uniform(0.55, 0.9))
        if s > 4.4:
            rock(col, x + rr.uniform(-3, 3), y + rr.uniform(-3, 3), s * 0.5,
                 seed + 400 + i, z=0.0, squash=0.7)
    for i in range(240):
        x, y = rr.uniform(-170, 170), rr.uniform(-100, 100)
        if blocked(x, y, 2.0) or rr.random() < 0.4:
            continue
        rock(col, x, y, rr.uniform(0.35, 1.9), seed + 900 + i, z=-0.12,
             squash=rr.uniform(0.45, 0.85))


# --------------------------------------------------------------------- grass

def grass_tuft(col, x, y, h=0.55, seed=0):
    rr = random.Random(seed)
    grp = []
    for i in range(rr.randint(3, 7)):
        a = rr.uniform(0, math.tau)
        lean = rr.uniform(0.1, 0.45)
        bh = h * rr.uniform(0.55, 1.15)
        grp.append(prism("GRASS_%d_%d" % (seed, i), 0.011, 0.0, bh, 3, col,
                         (x + math.cos(a) * rr.uniform(0, 0.18),
                          y + math.sin(a) * rr.uniform(0, 0.18), 0.0),
                         (lean * math.sin(a), -lean * math.cos(a), rr.uniform(0, math.tau)),
                         mats("M_Grass_Dead"), 0.0, 'smooth', cap=False))
    return grp


def build_grass(col, count=240, seed=300):
    rr = random.Random(seed)
    made = 0
    tries = 0
    while made < count and tries < count * 12:
        tries += 1
        x, y = rr.uniform(-146, 146), rr.uniform(-80, 86)
        if blocked(x, y, 0.4):
            continue
        grass_tuft(col, x, y, rr.uniform(0.3, 0.8), seed + made)
        made += 1


# --------------------------------------------------------------------- crystals

def crystal_fan(col, x, y, scale=1.0, colour="M_Crystal_Violet", count=7, seed=0,
                light=True):
    rr = random.Random(seed)
    grp = []
    for i in range(count):
        a = rr.uniform(0, math.tau)
        dist = rr.uniform(0.0, 1.4) * scale
        h = rr.uniform(0.9, 3.2) * scale
        rad = rr.uniform(0.2, 0.5) * scale
        tilt = rr.uniform(0.05, 0.4)
        grp.append(prism("CRYSFAN_%d_%d" % (seed, i), rad, rad * 0.26, h, 6, col,
                         (x + math.cos(a) * dist, y + math.sin(a) * dist, -0.08),
                         (tilt * math.sin(a), -tilt * math.cos(a), rr.uniform(0, math.tau)),
                         mats(colour), 0.0, 'smooth'))
    if light:
        point_light(col, "L_CRYS_%d" % seed, (x, y, 1.3 * scale), 20.0 * scale,
                    (0.55, 0.25, 1.0) if "Violet" in colour else (0.15, 0.75, 1.0),
                    0.5, False)
    return grp


def build_crystal_field(col):
    rr = random.Random(900)
    # hero formations beside the zones, plus a broad scatter
    heroes = [(118, 40), (100, 18), (132, 22), (84, 6), (60, 52), (30, 60),
              (74, -46), (36, -60), (108, 70), (-10, 66), (-58, 60), (-120, 8),
              (-118, 74), (128, -30), (-90, -70)]
    for i, (x, y) in enumerate(heroes):
        crystal_fan(col, x, y, rr.uniform(1.5, 2.4),
                    "M_Crystal_Cyan" if i % 3 == 0 else "M_Crystal_Violet",
                    8, 1000 + i)
    made = 0
    tries = 0
    while made < 150 and tries < 900:
        tries += 1
        x, y = rr.uniform(-146, 146), rr.uniform(-80, 84)
        if blocked(x, y, 1.2):
            continue
        s = rr.uniform(0.3, 0.95)
        crystal_fan(col, x, y, s, "M_Crystal_Violet" if rr.random() < 0.7 else "M_Crystal_Cyan",
                    rr.randint(3, 5), 2000 + made, light=(s > 0.7))
        made += 1


# Spots traced on the concept map by the earlier layout pass.
TREES = [(232, 600, 1.1), (300, 520, 1.0), (378, 572, 1.15), (470, 512, 0.95),
         (520, 622, 1.05), (150, 482, 0.9), (250, 700, 1.1), (340, 660, 1.0),
         (828, 522, 1.05), (862, 458, 0.95), (934, 542, 1.1), (1004, 500, 0.9),
         (1078, 472, 1.0), (1142, 524, 0.95), (60, 560, 1.0), (430, 730, 1.05)]
CRYS_SPOTS = [(190, 640), (270, 560), (330, 620), (400, 660), (455, 580), (500, 700),
              (560, 650), (120, 620), (210, 760), (290, 780), (370, 720), (450, 780),
              (590, 560), (620, 640), (700, 600), (760, 660), (800, 600), (860, 620),
              (900, 560), (940, 620), (990, 580), (1040, 620), (1100, 600), (1150, 640),
              (700, 720), (760, 760), (830, 720), (890, 780), (960, 740), (1020, 780),
              (60, 700), (100, 760)]


def build_crystal_trees(col):
    rr = random.Random(4242)
    trees = []
    for i, (px, py, s) in enumerate(TREES):
        kind = "A" if i % 2 == 0 else "B"
        x, y = P(px, py)
        obj = place("SM_CrystalTree_%s" % kind, col, (x, y, -0.2), yaw=(i * 37) % 360,
                    scale=s * 2.5, name="CRYS_TREE_%02d" % i)
        trees.append(obj)
        point_light(col, "L_TREE_%02d" % i, (x, y, 3.4 * s), 55.0 * s,
                    (0.55, 0.22, 1.0) if i % 3 else (0.15, 0.7, 1.0), 1.6, False)
    # a few extra large trees to thicken the forest read
    for i, (px, py, s) in enumerate(((120, 800, 1.2), (330, 860, 1.25),
                                     (520, 800, 1.15), (180, 700, 1.1))):
        x, y = P(px, py)
        place("SM_CrystalTree_%s" % ("A" if i % 2 else "B"), col, (x, y, -0.2),
              yaw=(i * 61) % 360, scale=s * 2.5, name="CRYS_TREE_X%02d" % i)
        point_light(col, "L_TREEX_%02d" % i, (x, y, 3.4 * s), 55.0 * s,
                    (0.55, 0.22, 1.0), 1.6, False)
    return trees


def build_crystal_spots(col):
    rr = random.Random(515)
    for i, (px, py) in enumerate(CRYS_SPOTS):
        s = rr.uniform(0.65, 1.5)
        kind = "SM_Crystal_Cluster" if i % 3 else "SM_Crystal_Shard"
        x, y = P(px, py)
        place(kind, col, (x, y, 0.0), yaw=rr.uniform(0, 360), scale=s,
              name="CRYS_%02d" % i)
    for i, (px, py) in enumerate(((950, 330), (1050, 330), (1130, 900), (1310, 900),
                                  (1080, 860))):
        x, y = P(px, py)
        place("SM_Crystal_Cluster", col, (x, y, 0.0), yaw=i * 40, scale=1.1,
              name="CRYS_EDGE_%d" % i)


def build_motes(col, count=240, seed=77):
    rr = random.Random(seed)
    me_small = bpy.data.meshes.new("MOTE")
    v = [(0.06, 0, 0), (-0.03, 0.05, 0), (-0.03, -0.05, 0), (0, 0, 0.08)]
    me_small.from_pydata(v, [], [(0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)])
    me_small.materials.append(mats("M_Ember"))
    for i in range(count):
        x, y = rr.uniform(-145, 145), rr.uniform(-82, 84)
        obj = bpy.data.objects.new("MOTE_%03d" % i, me_small)
        obj.location = (x, y, rr.uniform(0.4, 7.0))
        obj.scale = (rr.uniform(0.6, 1.8),) * 3
        col.objects.link(obj)


def build_terrain(col):
    return build_ground(col)


def build_scatter(col):
    build_boulders(col)
    build_crystal_trees(col)
    build_crystal_spots(col)
    build_crystal_field(col)
    build_grass(col, 520)
    build_motes(col, 240)
