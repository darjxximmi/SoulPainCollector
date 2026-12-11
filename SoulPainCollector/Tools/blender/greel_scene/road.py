"""The neon road: spline ribbon, glowing kerbs, fences, lamps, roadside props.

The three splines are the ones already used by the Unreal build (see
build_layout.py): A runs the length of the level past the town, B forks south
to the cathedral court, C climbs to the arena ring.
"""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import core
from .core import (P, MeshBuilder, collection, mats, place, point_light, prism, box,
                   disc, rnd)

ROAD_Z = 0.30
HALF_W = 4.0

ROAD_A = [(0, 352), (150, 345), (300, 338), (450, 330), (560, 318), (640, 300),
          (700, 282), (780, 262), (860, 252), (950, 245), (1040, 232), (1130, 222),
          (1230, 215), (1330, 215), (1400, 235), (1430, 280), (1435, 340),
          (1415, 400), (1395, 450), (1370, 495), (1355, 540), (1362, 588)]
ROAD_B = [(640, 300), (615, 370), (620, 440), (660, 505), (720, 560), (790, 605),
          (870, 640), (960, 668), (1050, 690)]
ROAD_C = [(1040, 232), (1000, 190), (985, 160)]

JUNCTIONS = [(640, 300), (1040, 232), (1270, 505)]


def catmull(pts, samples_per_seg=10):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(p[-2])
    return out


def resample(pts, step=2.5):
    out = [pts[0]]
    acc = 0.0
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d < 1e-6:
            continue
        t = 0.0
        while t + (step - acc) / d <= 1.0:
            t += (step - acc) / d
            acc = 0.0
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        acc += d - d * t
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


def offset_path(pts, dist):
    out = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        out.append((x - dy / ln * dist, y + dx / ln * dist))
    return out


def _ribbon_mesh(name, pts, half_w, z, skirt, mat):
    verts, faces = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        verts += [(x + nx * half_w, y + ny * half_w, z),
                  (x - nx * half_w, y - ny * half_w, z),
                  (x + nx * half_w, y + ny * half_w, z - skirt),
                  (x - nx * half_w, y - ny * half_w, z - skirt)]
    for i in range(n - 1):
        a = i * 4
        faces.append((a, a + 1, a + 5, a + 4))
        if skirt > 0:
            faces.append((a, a + 4, a + 6, a + 2))
            faces.append((a + 1, a + 3, a + 7, a + 5))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.materials.append(mats(mat))
    obj = bpy.data.objects.new(name, me)
    return obj


def ribbon_with_skirt(name, col, pts, half_w, z, mat, skirt=0.32):
    obj = _ribbon_mesh(name, pts, half_w, z, skirt, mat)
    col.objects.link(obj)
    return obj


def edge_strip(name, col, pts, offset, width, z, mat):
    path = offset_path(pts, offset)
    verts, faces = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(len(path) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        verts.append((x + nx * width * 0.5, y + ny * width * 0.5, z))
        verts.append((x - nx * width * 0.5, y - ny * width * 0.5, z))
    for i in range(len(path) - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mats(mat))
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    return obj


def build_one_road(col, name, px_pts, lamps=True, fences=True, z=ROAD_Z):
    world = [P(*p) for p in px_pts]
    pts = resample(catmull(world, 9), 2.2)
    ribbon_with_skirt(name + "_SHOULDER", col, pts, HALF_W + 1.35, z - 0.07,
                      "M_Gravel_Shoulder", skirt=0.42)
    ribbon_with_skirt(name + "_ASPHALT", col, pts, HALF_W, z, "M_Asphalt")
    for side in (1, -1):
        edge_strip(name + "_KERB%d" % side, col, pts, side * (HALF_W - 0.22),
                   0.34, z + 0.012, "M_Neon_Amber")
        edge_strip(name + "_LIN%d" % side, col, pts, side * (HALF_W - 0.9),
                   0.06, z + 0.014, "M_Neon_Amber")
    return pts


def near_junction(x, y, pad=9.0):
    for (px, py) in JUNCTIONS:
        jx, jy = P(px, py)
        if (x - jx) ** 2 + (y - jy) ** 2 < pad * pad:
            return True
    return False


def build_fence(col, name, pts, side, dist):
    path = offset_path(pts, side * dist)
    objs = []
    for i in range(1, len(path)):
        a, b = path[i - 1], path[i]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg < 1e-4:
            continue
        mid = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
        if near_junction(mid[0], mid[1], 8.5):
            continue
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        objs.append(place("SM_Fence_Rail_4m", col, (mid[0], mid[1], 0.0), yaw=ang,
                          scale=seg / 4.0, name="FENCE_%s_%03d" % (name, i)))
    return objs


def build_lamps(col, name, pts, spacing=24.0, side_start=1):
    objs = []
    acc = 0.0
    side = side_start
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        if acc < spacing:
            continue
        acc = 0.0
        if near_junction(*a, pad=10.0):
            continue
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        off = offset_path([a, b], side * (HALF_W + 1.3))[1]
        objs.append(place("SM_Lamp_Post", col, (off[0], off[1], 0.0), yaw=ang,
                          name="LAMP_%s_%03d" % (name, i)))
        point_light(col, "L_ROAD_%s_%03d" % (name, i), (off[0], off[1], 4.05),
                    95.0, (1.0, 0.60, 0.26), 1.3, False)
        side = -side
    return objs


def build_roadside_props(col, pts, seed=11):
    rr = random.Random(seed)
    mb = MeshBuilder("ROADSIDE_PROPS_%d" % seed, col,
                     ["M_Wood_Dark", "M_Metal_Rust", "M_Rock"])
    acc = 0.0
    for i in range(1, len(pts)):
        a, b = pts[i - 1], pts[i]
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        if acc < 30:
            continue
        acc = 0.0
        side = rr.choice((1, -1))
        pos = offset_path([a, b], side * rr.uniform(HALF_W + 2.2, HALF_W + 4.5))[1]
        if near_junction(pos[0], pos[1], 10):
            continue
        kind = rr.random()
        if kind < 0.3:
            mb.cyl(0.34, 0.3, rr.uniform(0.75, 1.05), 10, (pos[0], pos[1], 0), mat=0)
        elif kind < 0.55:
            mb.box((rr.uniform(0.8, 1.2),) * 2 + (rr.uniform(0.55, 0.9),),
                   (pos[0], pos[1], 0), (0, 0, rr.uniform(0, 6)), mat=0, pivot='bottom')
        elif kind < 0.75:
            mb.cyl(0.44, 0.44, 0.2, 8, (pos[0], pos[1] + 0.2, 0), mat=1)
        elif kind < 0.9:
            mb.box((0.16, 0.16, rr.uniform(2.2, 3.0)), (pos[0], pos[1], 0),
                   (rr.uniform(-0.08, 0.08), 0, 0), mat=0, pivot='bottom')
        else:
            mb.cyl(0.05, 0.05, 1.4, 6, (pos[0], pos[1], 0), mat=1)
    mb.build(bevel=0.02)


def junction_pad(col, px, r=6.4, name="JUNCTION"):
    x, y = P(*px)
    disc(name, r, 44, col, (x, y, ROAD_Z - 0.004), (0, 0, 0), mats("M_Asphalt"))
    disc(name + "_KERB", r + 0.5, 44, col, (x, y, ROAD_Z - 0.03), (0, 0, 0),
         mats("M_Neon_Amber"), r_inner=r + 0.36)


def build_roads(col):
    a = build_one_road(col, "ROAD_A", ROAD_A)
    b = build_one_road(col, "ROAD_B", ROAD_B, lamps=True)
    c = build_one_road(col, "ROAD_C", ROAD_C, fences=False)
    for px, r in ((JUNCTIONS[0], 7.0), (JUNCTIONS[1], 6.2), (JUNCTIONS[2], 6.4)):
        junction_pad(col, px, r, "JUNCTION_%d_%d" % px)

    fcol = collection("FENCES")
    for name, pts in (("A", a), ("B", b)):
        for side in (1, -1):
            build_fence(fcol, name + ("L" if side > 0 else "R"), pts, side, 5.6)

    lcol = collection("LAMPS")
    build_lamps(lcol, "A", a, 24.0, 1)
    build_lamps(lcol, "B", b, 26.0, -1)
    build_roadside_props(col, a, 12)
    build_roadside_props(col, b, 13)
    return a, b, c
