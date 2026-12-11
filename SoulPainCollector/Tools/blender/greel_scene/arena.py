"""The arena ring at (1000, 92): packed-dirt floor, pillar ring, gate, lights."""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import core
from .core import P, box, prism, disc, torus, place, mats, point_light

CX, CY = 1000, 92


def build(col, fx):
    x, y = P(CX, CY)
    place("SM_Arena_Floor", col, (x, y, 0.0), yaw=0.0, name="ARENA_FLOOR")
    torus("ARENA_RIM", 10.6, 0.22, 72, 6, col, (x, y, 0.12), (0, 0, 0),
          mats("M_Neon_Amber"))
    torus("ARENA_RIM_IN", 9.6, 0.1, 72, 5, col, (x, y, 0.1), (0, 0, 0),
          mats("M_Rune_Red"))

    # eight pillars facing the centre
    for i in range(8):
        ang = math.radians(i * 45.0 + 22.5)
        px, py = x + math.cos(ang) * 10.5, y + math.sin(ang) * 10.5
        place("SM_Arena_Pillar", col, (px, py, 0.0),
              yaw=math.degrees(ang) + 90.0, scale=1.0, name="ARENA_PILLAR_%02d" % i)
        place("SM_Brazier", col, (px + math.cos(ang) * 1.1,
                                  py + math.sin(ang) * 1.1, 4.83),
              yaw=math.degrees(ang), scale=0.8, name="ARENA_PILLAR_BRAZ_%02d" % i)
        point_light(fx, "L_ARENA_PILLAR_%02d" % i, (px, py, 5.6), 26.0,
                    (1.0, 0.45, 0.14), 0.6, False)

    # fence ring, open at the gate (north)
    for i in range(18):
        ang = math.radians(i * 20.0)
        if abs(((math.degrees(ang) + 90) % 360) - 0) < 26:
            continue
        px, py = x + math.cos(ang) * 11.6, y + math.sin(ang) * 11.6
        place("SM_Fence_Rail_4m", col, (px, py, 0.0),
              yaw=math.degrees(ang) + 90.0, scale=1.05, name="ARENA_FENCE_%02d" % i)

    place("SM_Gate_Broken", col, (x, y - 11.6, 0.0), yaw=0.0, scale=1.15,
          name="ARENA_GATE")
    point_light(fx, "L_ARENA_GATE", (x, y - 10.6, 3.0), 120.0, (0.3, 0.85, 1.0),
                1.2, False)

    for i, (px, py, yaw) in enumerate(((962, 62, 160.0), (1038, 62, 200.0))):
        gx, gy = P(px, py)
        place("SM_Floodlight", col, (gx, gy, 0.0), yaw=yaw, name="ARENA_FLOOD_%d" % i)
        core.spot_light(fx, "L_ARENA_FLOOD_%d" % i, (gx, gy, 4.3), 900.0,
                        (0.62, 0.72, 1.0), 42.0, 0.5, target=(x, y, 0.5))

    for i, ang in enumerate((135.0, 225.0, 45.0, 315.0)):
        a = math.radians(ang)
        px, py = x + math.cos(a) * 13.0, y + math.sin(a) * 13.0
        place("SM_Brazier", col, (px, py, 0.0), yaw=ang, name="ARENA_BRAZ_%d" % i)
        point_light(fx, "L_ARENA_FIRE_%d" % i, (px, py, 1.6), 150.0,
                    (1.0, 0.42, 0.12), 1.0, False)

    for i, (px, py, yaw) in enumerate(((970, 108, 90.0), (1030, 108, 90.0))):
        gx, gy = P(px, py)
        place("SM_Sandbag_Wall", col, (gx, gy, 0.0), yaw=yaw, name="ARENA_SAND_%d" % i)

    # scattered scrap and crates
    rr = random.Random(19)
    for i in range(10):
        ang = rr.uniform(0, math.tau)
        dist = rr.uniform(6.5, 12.0)
        place(rr.choice(("SM_Crate", "SM_MechScrap", "SM_Barricade_Scrap")), col,
              (x + math.cos(ang) * dist, y + math.sin(ang) * dist, 0.0),
              yaw=rr.uniform(0, 360), name="ARENA_PROP_%02d" % i)

    point_light(fx, "L_ARENA_KEY", (x, y, 7.0), 190.0, (0.72, 0.82, 1.0), 2.0, False)
    point_light(fx, "L_ARENA_RED", (x, y, 2.0), 70.0, (1.0, 0.14, 0.2), 1.6, False)
    from . import terrain
    terrain.reserve(x, y, 14.0)
