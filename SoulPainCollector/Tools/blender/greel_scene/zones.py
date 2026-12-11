"""The three enemy zones: bandit camp, ruined checkpoint and corrupted shrine.

Anchors come from build_layout.py: zone A at (655, 292), zone B at (410, 378),
shrine at (1000, 350).
"""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import core
from .core import P, box, prism, disc, torus, place, mats, point_light, rnd, sphere


def ring_glow(col, fx, x, y, r, colour="M_Rune_Red", width=0.35, z=0.26, n=6):
    torus("ZONE_RING_%d_%d" % (x, y), r, width * 0.5, 64, 6, col,
          (x, y, z), (0, 0, 0), mats(colour))


def camp(col, fx, px, py, altitude=0.0, kind="A"):
    x, y = P(px, py)
    place("SM_Zone_Base", col, (x, y, 0.02), yaw=0.0, name="ZONE_%s_BASE" % kind)
    ring_glow(col, fx, x, y, 8.4)
    rr = random.Random(int(px))

    if kind == "A":
        place("SM_Altar", col, (x, y, 0.22), yaw=18.0, scale=1.35,
              name="ZONE_A_ALTAR")
        for i, ang in enumerate((45, 135, 225, 315)):
            a = math.radians(ang)
            place("SM_Brazier", col, (x + math.cos(a) * 6.6, y + math.sin(a) * 6.6, 0.22),
                  yaw=ang, name="ZONE_A_BRAZIER%d" % i)
            point_light(fx, "L_ZONE_A_FIRE%d" % i,
                        (x + math.cos(a) * 6.6, y + math.sin(a) * 6.6, 1.5),
                        150.0, (1.0, 0.42, 0.12), 0.9, False)
        place("SM_WatchTower", col, (x + 8.0, y - 6.0, 0.0), yaw=-30.0, scale=1.25,
              name="ZONE_A_WATCH")
        place("SM_Wagon", col, (x - 7.0, y + 3.2, 0.0), yaw=112.0, scale=1.0,
              name="ZONE_A_WAGON")
        for i in range(6):
            place("SM_Crate", col, (x + rr.uniform(-7, 7), y + rr.uniform(-7, 7), 0.22),
                  yaw=rr.uniform(0, 360), name="ZONE_A_CRATE%d" % i)
        place("SM_Barricade_Scrap", col, (x - 5.0, y - 6.2, 0.22), yaw=-40.0,
              name="ZONE_A_BARRIER")
    else:
        for i, ang in enumerate((20, 110, 200, 290)):
            a = math.radians(ang)
            place("SM_Barricade_Scrap", col,
                  (x + math.cos(a) * 6.4, y + math.sin(a) * 6.4, 0.22),
                  yaw=ang + 90, name="ZONE_B_BARRIER%d" % i)
        place("SM_Wagon", col, (x - 3.4, y + 2.6, 0.22), yaw=24.0, name="ZONE_B_WAGON")
        place("SM_BurnBarrel", col, (x + 2.6, y + 1.4, 0.22), yaw=0.0,
              name="ZONE_B_BURN")
        point_light(fx, "L_ZONE_B_FIRE", (x + 2.6, y + 1.4, 1.6), 160.0,
                    (1.0, 0.45, 0.14), 0.9, False)
        for i in range(5):
            place("SM_Crate", col, (x + rr.uniform(-6, 6), y + rr.uniform(-6, 6), 0.22),
                  yaw=rr.uniform(0, 360), name="ZONE_B_CRATE%d" % i)
        place("SM_MechScrap", col, (x + 5.4, y - 3.0, 0.22), yaw=60.0, name="ZONE_B_SCRAP")

    point_light(fx, "L_ZONE_%s" % kind, (x, y, 2.4), 55.0, (1.0, 0.14, 0.22), 1.6, False)
    terrain_reserve(x, y, 13.0)


def terrain_reserve(x, y, r):
    from . import terrain
    terrain.reserve(x, y, r)


def shrine(col, fx, px, py):
    x, y = P(px, py)
    place("SM_Zone_Base", col, (x, y, 0.02), yaw=0.0, scale=0.85, name="SHRINE_BASE")
    ring_glow(col, fx, x, y, 6.8, "M_Rune_Red", 0.3)

    # stairs up to a small dais
    for i in range(4):
        box("SHRINE_STEP%d" % i, (6.4 - i * 0.9, 1.1, 0.22), col,
            (x, y - 3.2 + i * 1.1, 0.22 + i * 0.22), (0, 0, 0),
            mats("M_Stone_Gothic"), bevel=0.04)
    place("SM_Altar", col, (x, y + 0.6, 1.1), yaw=0.0, scale=1.2, name="SHRINE_ALTAR")
    place("SM_Shrine_Arch", col, (x, y - 1.4, 1.15), yaw=0.0, scale=1.5,
          name="SHRINE_ARCH")
    place("SM_Shrine_Arch", col, (x, y + 2.2, 1.15), yaw=180.0, scale=1.35,
          name="SHRINE_ARCH_BACK")
    for i, (ox, oy) in enumerate(((-4.6, 1.0), (4.6, 1.0), (-3.0, 3.4), (3.0, 3.4))):
        place("SM_Crystal_Cluster", col, (x + ox, y + oy, 0.0),
              yaw=i * 47.0, scale=2.6, name="SHRINE_CRYS%d" % i)
        point_light(fx, "L_SHRINE_CRYS%d" % i, (x + ox, y + oy, 2.0), 90.0,
                    (0.55, 0.22, 1.0), 1.1, False)
    place("SM_Floodlight", col, (x - 6.0, y - 3.0, 0.0), yaw=150.0, scale=1.0,
          name="SHRINE_FLOOD")
    place("SM_Floodlight", col, (x + 6.0, y - 3.0, 0.0), yaw=210.0, scale=1.0,
          name="SHRINE_FLOOD2")
    place("SM_Pillar_Broken", col, (x - 7.4, y + 4.2, 0.0), yaw=20.0, scale=1.0,
          name="SHRINE_PILLAR1")
    place("SM_Pillar_Broken", col, (x + 7.4, y + 3.6, 0.0), yaw=-16.0, scale=1.0,
          name="SHRINE_PILLAR2")
    point_light(fx, "L_SHRINE", (x, y, 3.2), 120.0, (0.55, 0.24, 1.0), 1.8, False)
    point_light(fx, "L_SHRINE_RUNE", (x, y, 0.8), 60.0, (1.0, 0.14, 0.24), 1.2, False)
    terrain_reserve(x, y, 10.0)


def build(col, fx):
    camp(col, fx, 655, 292, kind="A")
    camp(col, fx, 410, 378, kind="B")
    shrine(col, fx, 1000, 350)
