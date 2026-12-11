"""Cathedral and boss court at (1255, 552) with the ritual circle at (1215, 690).

The cathedral is the kit's 108-piece set merged into one object (the meshes are
read from the source collection, nothing is mutated there).
"""

import math
import random

import bpy
from mathutils import Euler, Matrix, Vector

from . import core
from .core import P, box, prism, disc, torus, place, mats, point_light, sphere

CATH_PX = (1255, 552)
RITUAL_PX = (1215, 690)


def build_cathedral(col):
    src = bpy.data.collections.get("CATHEDRAL")
    if src is None:
        raise RuntimeError("kit cathedral collection missing")
    merged = core.merge_objects("CATHEDRAL_JOINED", col, list(src.objects),
                                recentre=True)
    cx, cy = P(*CATH_PX)
    merged.location = (cx, cy, 0.0)
    merged.rotation_euler = Euler((0, 0, math.radians(180.0)), 'XYZ')
    return merged


def build_court(col, fx):
    rx, ry = P(*RITUAL_PX)
    place("SM_Ritual_Circle", col, (rx, ry, 0.06), yaw=0.0, scale=1.3,
          name="BOSS_RITUAL")

    cx, cy = P(*CATH_PX)
    # knight statues flanking the portal
    for i, (px, py) in enumerate(((1218, 606), (1296, 606))):
        gx, gy = P(px, py)
        place("SM_Statue_Knight", col, (gx, gy, 0.0), yaw=180.0, scale=1.15,
              name="CATH_KNIGHT_%d" % i)
        box("CATH_KNIGHT_PLINTH_%d" % i, (2.4, 2.4, 1.1), col, (gx, gy, 0.0),
            (0, 0, 0), mats("M_Stone_Gothic"), bevel=0.06)
        point_light(fx, "L_KNIGHT_%d" % i, (gx, gy - 1.4, 4.0), 30.0,
                    (1.0, 0.22, 0.26), 0.7, False)

    # court wall ring, open where the cathedral itself closes the space
    for i in range(10):
        ang = i * 36.0
        rad = math.radians(ang)
        px = 1215 + math.cos(rad) * 152
        py = 690 + math.sin(rad) * 152
        if py > 830 or py < 470 or i in (0, 9):   # gaps: road in, north side
            continue
        place("SM_Arena_Wall_4m", col, (P(px, py)[0], P(px, py)[1], 0.0),
              yaw=ang + 90, name="CATH_WALL_%02d" % i)
        if i % 2 == 0:
            box("CATH_WALL_PIN_%02d" % i, (0.9, 0.9, 4.6), col,
                (P(px, py)[0], P(px, py)[1], 0.0), (0, 0, math.radians(ang + 90)),
                mats("M_Stone_Gothic"), bevel=0.05)

    for i, ang in enumerate((200, 240, 300, 340, 20, 60, 120, 160)):
        rad = math.radians(ang)
        px = 1215 + math.cos(rad) * 118
        py = 690 + math.sin(rad) * 118
        if py > 820 or py < 645:
            continue
        gx, gy = P(px, py)
        place("SM_Brazier", col, (gx, gy, 0.0), yaw=ang, name="CATH_BRAZ_%d" % i)
        point_light(fx, "L_CATH_FIRE_%d" % i, (gx, gy, 1.7), 150.0,
                    (1.0, 0.42, 0.12), 1.0, False)

    for i, (px, py, yaw) in enumerate(((1130, 640, 20), (1160, 760, -10),
                                       (1290, 780, 15), (1180, 600, 0))):
        place("SM_Pillar_Broken", col, (P(px, py)[0], P(px, py)[1], 0.0),
              yaw=yaw, name="CATH_PILLAR_%d" % i)

    place("SM_Crate", col, (P(1110, 720)[0], P(1110, 720)[1], 0.0), yaw=20.0,
          name="CATH_CRATE_1")
    place("SM_Crate", col, (P(1125, 735)[0], P(1125, 735)[1], 0.0), yaw=-10.0,
          name="CATH_CRATE_2")
    place("SM_Barricade_Scrap", col, (P(1330, 700)[0], P(1330, 700)[1], 0.0),
          yaw=70.0, name="CATH_BARRIER")

    # bone piles around the ritual ring
    rr = random.Random(303)
    for i in range(14):
        ang = rr.uniform(0, math.tau)
        dist = rr.uniform(8.0, 17.0)
        bx_ = rx + math.cos(ang) * dist
        by_ = ry + math.sin(ang) * dist
        box("CATH_BONES_%d" % i, (rr.uniform(0.5, 1.1), 0.16, 0.1), col,
            (bx_, by_, 0.1), (0, rr.uniform(0, 3), rr.uniform(0, 6)),
            mats("M_Bone"), bevel=0.02)

    point_light(fx, "L_CATH_FACADE", (cx, cy + 13.0, 9.0), 520.0,
                (1.0, 0.12, 0.16), 2.4, False)
    point_light(fx, "L_CATH_RITUAL", (rx, ry, 2.2), 240.0, (1.0, 0.12, 0.18),
                2.6, False)
    point_light(fx, "L_CATH_PORTAL", (cx, cy + 8.0, 4.0), 140.0,
                (1.0, 0.2, 0.2), 1.4, False)
    from . import terrain
    terrain.reserve(cx, cy, 20.0)
    terrain.reserve(rx, ry, 20.0)


def build(col, fx):
    build_cathedral(col)
    build_court(col, fx)
