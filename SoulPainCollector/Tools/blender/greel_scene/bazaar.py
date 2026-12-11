"""The bazaar: oval plaza, stall ring, well, lanterns and string lights."""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import core
from .core import P, box, prism, disc, place, mats, point_light, cable

CX_PX, CY_PX = 1180, 230


def build(col, fx):
    bx, by = P(CX_PX, CY_PX)
    rr = random.Random(61)

    place("SM_Bazaar_Floor", col, (bx, by, 0.0), yaw=0.0,
          scale=(1.34, 1.72, 1.0), name="BAZAAR_FLOOR")
    # paved rim so the oval reads as a built platform
    disc("BAZAAR_RIM", 1.0, 64, col, (bx, by, 0.02), (0, 0, 0), mats("M_Flagstone"),
         r_inner=0.0)
    bpy.data.objects["BAZAAR_RIM"].scale = (30.0, 21.0, 1.0)
    bpy.data.objects["BAZAAR_RIM"].location.z = -0.06

    place("SM_Well_Center", col, (bx, by, 0.05), yaw=22.0, scale=1.0, name="BAZAAR_WELL")
    point_light(fx, "L_WELL", (bx, by, 3.2), 170.0, (1.0, 0.66, 0.32), 1.4, False)
    box("WELL_LAMP", (0.5, 0.5, 0.35), col, (bx, by, 4.0), (0, 0, 0.4),
        mats("M_Neon_Amber"), bevel=0.05)

    # stall ring, facing inward
    for i in range(8):
        ang = i * 45.0
        rad = math.radians(ang)
        sx = bx + math.cos(rad) * 14.0
        sy = by + math.sin(rad) * 14.0
        place("SM_Stall_Tent", col, (sx, sy, 0.0), yaw=ang + 90.0, scale=1.8,
              name="STALL_%02d" % i)
        place("SM_Stall_Tent", col, (sx - math.cos(rad) * 2.2,
                                     sy - math.sin(rad) * 2.2, 0.0),
              yaw=ang + 90.0, scale=1.55, name="STALL_B%02d" % i)
        point_light(fx, "L_STALL_%02d" % i, (sx, sy, 2.9), 95.0,
                    (1.0, 0.62, 0.3), 0.9, False)
    # awnings over the inner counter ring
    for i in range(8):
        ang = i * 45.0 + 22.0
        rad = math.radians(ang)
        ax = bx + math.cos(rad) * 17.0
        ay = by + math.sin(rad) * 17.0
        place("SM_Awning", col, (ax, ay, 3.2), yaw=ang + 90.0, scale=1.2,
              name="BAZAAR_AWNING_%02d" % i)
    # goods on tables inside the ring
    for i in range(10):
        ang = math.radians(i * 36.0 + 18.0)
        gx = bx + math.cos(ang) * 10.6
        gy = by + math.sin(ang) * 10.6
        place("SM_Stall_Goods", col, (gx, gy, 0.0), yaw=math.degrees(ang) + 90,
              scale=1.35, name="GOODS_%02d" % i)

    # lantern posts around the well circle
    for i in range(8):
        rad = math.radians(i * 45.0)
        lx = bx + math.cos(rad) * 8.0
        ly = by + math.sin(rad) * 8.0
        box("LANTERN_POST_%02d" % i, (0.14, 0.14, 3.5), col, (lx, ly, 0),
            (0, 0, 0), mats("M_Metal_Rust"), bevel=0.02)
        box("LANTERN_ARM_%02d" % i, (0.5, 0.1, 0.1), col,
            (lx + math.cos(rad) * 0.25, ly + math.sin(rad) * 0.25, 3.45),
            (0, 0, math.degrees(rad)), mats("M_Metal_Rust"), bevel=0.0)
        place("SM_Lantern", col, (lx + math.cos(rad) * 0.5,
                                  ly + math.sin(rad) * 0.5, 3.15),
              yaw=0.0, name="LANTERN_%02d" % i)
        point_light(fx, "L_LANTERN_%02d" % i,
                    (lx + math.cos(rad) * 0.5, ly + math.sin(rad) * 0.5, 3.2),
                    38.0, (1.0, 0.7, 0.35), 0.5, False)

    # string lights strung between six posts at r=6
    poles = []
    for i in range(6):
        rad = math.radians(i * 60.0 + 30.0)
        px_, py_ = bx + math.cos(rad) * 6.4, by + math.sin(rad) * 6.4
        box("STR_POST_%02d" % i, (0.12, 0.12, 4.8), col, (px_, py_, 0),
            (0, 0, 0), mats("M_Wood_Dark"), bevel=0.02)
        poles.append((px_, py_))
    for i in range(6):
        a = poles[i]
        b = poles[(i + 1) % 6]
        place("SM_StringLights", col, ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, 4.55),
              yaw=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), scale=1.0,
              name="STRINGS_%02d" % i)
        cable(fx, (a[0], a[1], 4.7), (b[0], b[1], 4.7), sag=0.25, name="STRWIRE_%02d" % i)

    # crates, barrels, sacks and a wagon around the stalls
    for i in range(34):
        rad = rr.uniform(0, math.tau)
        dist = rr.uniform(4.5, 20.0)
        cx = bx + math.cos(rad) * dist * 1.25
        cy = by + math.sin(rad) * dist * 0.72
        kind = rr.random()
        if kind < 0.45:
            place("SM_Crate", col, (cx, cy, 0.0), yaw=rr.uniform(0, 360),
                  scale=rr.uniform(0.8, 1.25), name="BZ_CRATE_%02d" % i)
        elif kind < 0.8:
            place("SM_BurnBarrel", col, (cx, cy, 0.0), yaw=rr.uniform(0, 360),
                  scale=1.0, name="BZ_BARREL_%02d" % i)
        else:
            place("SM_Stall_Goods", col, (cx, cy, 0.0), yaw=rr.uniform(0, 360),
                  scale=1.1, name="BZ_GOODS_%02d" % i)
    place("SM_Wagon", col, (bx - 21.0, by + 6.0, 0.0), yaw=64.0, scale=1.0,
          name="BZ_WAGON")

    # perimeter fence with two openings (north-west and south)
    for i in range(20):
        ang = math.radians(i * 18.0)
        if 150 < i * 18 < 210 or 330 < i * 18 < 360 or i * 18 < 10:
            continue
        fx_ = bx + math.cos(ang) * 24.0 * 1.05
        fy_ = by + math.sin(ang) * 24.0 * 0.68
        place("SM_Fence_Rail_4m", col, (fx_, fy_, 0.0),
              yaw=math.degrees(ang) + 90.0, scale=1.15, name="BZ_FENCE_%02d" % i)
