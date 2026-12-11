"""Greel town: the main-street buildings and set dressing.

Positions are the ones from build_layout.py (main street row at y = 282 px,
buildings facing the street). Everything else here is set dressing added on
top: window glow, porch boards, sign masts, overhead wiring, clutter.
"""

import math
import random

import bpy
from mathutils import Euler, Vector

from . import core
from .core import P, box, prism, disc, place, mats, point_light, cable, MeshBuilder

FRONT_Y = 250
BACK_Y = 160
STREET_Y = 282

# (px, asset, scale) - front row, facing the street
FRONT = [(150, "SM_Town_Saloon_A", 1.85), (305, "SM_Town_Shop_B", 1.85),
         (425, "SM_Town_Workshop_C", 1.8), (550, "SM_Town_Saloon_A", 1.8),
         (672, "SM_Town_Workshop_C", 1.8), (795, "SM_Town_Saloon_A", 1.8),
         (912, "SM_Town_Saloon_A", 1.8)]
BACK = [(232, "SM_Town_Shop_B", 1.7), (372, "SM_Town_Workshop_C", 1.7),
        (512, "SM_Town_Saloon_A", 1.7), (652, "SM_Town_Workshop_C", 1.7),
        (792, "SM_Town_Shop_B", 1.7), (940, "SM_Town_Workshop_C", 1.7)]

DEPTH = {"SM_Town_Saloon_A": 9.2, "SM_Town_Shop_B": 7.09,
         "SM_Town_Workshop_C": 10.12, "SM_Town_Tower_D": 6.1}
WIDTH = {"SM_Town_Saloon_A": 10.0, "SM_Town_Shop_B": 7.0,
         "SM_Town_Workshop_C": 9.0, "SM_Town_Tower_D": 6.1}
HEIGHT = {"SM_Town_Saloon_A": 8.0, "SM_Town_Shop_B": 6.77,
          "SM_Town_Workshop_C": 8.0, "SM_Town_Tower_D": 16.28}


def put(col, name, asset, px, py, z=0.0, yaw=0.0, scale=1.0):
    x, y = P(px, py)
    return place(asset, col, (x, y, z), yaw=yaw, scale=scale, name=name)


def facade_dressing(col, fx, name, px, py, asset, scale, yaw):
    """Window glow, door light and a porch board on the street side."""
    x, y = P(px, py)
    depth = DEPTH[asset] * scale
    width = WIDTH[asset] * scale
    height = HEIGHT[asset] * scale
    sign = 1 if yaw == 180 else -1          # street side is +y for front row
    fy = y + sign * (depth * 0.5)
    rr = random.Random(int(px))
    # windows
    for i, (ox, oz) in enumerate(((-width * 0.28, height * 0.42),
                                  (width * 0.28, height * 0.42),
                                  (0.0, height * 0.68),
                                  (-width * 0.28, height * 0.68))):
        if rr.random() < 0.18:
            continue
        wx = x + ox
        quad = box("%s_WIN%d" % (name, i), (1.35, 0.08, 1.15), col,
                   (wx, fy + sign * 0.06, oz), (0, 0, 0), mats("M_Window_Warm"),
                   bevel=0.0)
        frame = box("%s_WINF%d" % (name, i), (1.6, 0.12, 1.4), col,
                    (wx, fy + sign * 0.02, oz), (0, 0, 0), mats("M_Wood_Dark"),
                    bevel=0.02)
        frame.location.z -= 0.06
        if i % 3 == 0:
            point_light(fx, "%s_WL%d" % (name, i), (wx, fy + sign * 1.2, oz),
                        26.0, (1.0, 0.72, 0.36), 0.9, False)
    # door glow
    box("%s_DOOR" % name, (1.5, 0.08, 2.4), col, (x, fy + sign * 0.05, 1.2),
        (0, 0, 0), mats("M_Window_Warm"), bevel=0.0)
    # porch boards in front of the facade
    pieces = max(1, int(round(width / 4.0)))
    for i in range(pieces):
        ox = -width * 0.5 + 2.0 + i * 4.0
        if abs(ox) > width * 0.5:
            continue
        place("SM_Boardwalk_4m", col,
              (x + ox, fy + sign * 1.15, 0.12), yaw=0.0 if sign > 0 else 180.0,
              name="%s_WALK%d" % (name, i))
    # porch posts
    for i in range(pieces):
        ox = -width * 0.5 + 2.0 + i * 4.0
        if abs(ox) > width * 0.5:
            continue
        box("%s_POST%d" % (name, i), (0.2, 0.2, 3.0), col,
            (x + ox, fy + sign * 1.9, 0.15), (0, 0, 0), mats("M_Wood_Dark"),
            bevel=0.02)


def sign_mast(col, name, px, py, z, height=5.4):
    """Thin mast so a floating billboard reads as mounted."""
    x, y = P(px, py)
    box(name + "_MAST", (0.22, 0.22, z + 1.0), col, (x, y - 0.35, 0),
        (0, 0, 0), mats("M_Metal_Rust"), bevel=0.02)
    box(name + "_ARM", (0.12, 1.6, 0.12), col, (x, y - 0.9, z - 0.3),
        (0, 0, 0), mats("M_Metal_Rust"), bevel=0.0)


def build_street(col, fx):
    rr = random.Random(31)

    for i, (px, asset, s) in enumerate(FRONT):
        name = "TOWN_F%02d" % i
        put(col, name, asset, px, FRONT_Y, 0.0, 180.0, s)
        facade_dressing(col, fx, name, px, FRONT_Y, asset, s, 180.0)

    for i, (px, asset, s) in enumerate(BACK):
        name = "TOWN_B%02d" % i
        put(col, name, asset, px, BACK_Y, 0.0, 0.0, s)
        facade_dressing(col, fx, name, px, BACK_Y, asset, s, 0.0)

    put(col, "TOWN_TOWER_D", "SM_Town_Tower_D", 700, 128, 0.0, 0.0, 2.0)
    point_light(fx, "L_TOWER_D", (*P(700, 128), 20.0), 90.0,
                (1.0, 0.2, 0.55), 1.4, False)

    put(col, "TOWN_WATER", "SM_WaterTower", 120, 140, 0.0, 0.0, 1.8)
    put(col, "TOWN_DISH", "SM_SatDish", 728, 118, 15.2, 220.0, 1.0)

    # neon blade sign and the two holo billboards
    put(col, "SIGN_BULL", "SM_NeonSign_Bull", 168, 272, 5.2, 90.0, 1.6)
    point_light(fx, "L_SIGN_BULL", (*P(168, 272), 6.0), 70.0,
                (1.0, 0.16, 0.5), 0.7, False)
    for i, (px, py, yaw, z) in enumerate(((318, 196, 200.0, 5.4),
                                          (612, 200, 160.0, 6.0),
                                          (790, 176, 195.0, 5.6))):
        put(col, "TOWN_HOLO%d" % i, "SM_HoloBillboard", px, py, z, yaw, 1.5)
        sign_mast(col, "HOLO%d" % i, px, py, z)
        point_light(fx, "L_HOLO%d" % i, (*P(px, py), z + 1.2), 70.0,
                    (0.52, 0.2, 1.0), 0.9, False)

    # awnings along the front porches
    for i, px in enumerate((240, 470, 720, 880)):
        put(col, "TOWN_AWNING%d" % i, "SM_Awning", px, 266, 3.3, 180.0, 1.4)

    # street lamps (the layout's seven-post row)
    for i, px in enumerate((110, 250, 385, 520, 660, 800, 930)):
        put(col, "TOWN_LAMP%d" % i, "SM_Lamp_Post", px, STREET_Y, 0.0, 0.0, 1.0)
        point_light(fx, "L_WARM_%d" % i, (*P(px, STREET_Y), 4.4), 105.0,
                    (1.0, 0.6, 0.25), 1.3, False)

    # overhead wiring down both sides of the street
    xs = [110, 250, 385, 520, 660, 800, 930]
    core.cables_along(fx, [P(px, STREET_Y - 9.5) for px in xs],
                      [4.6] * len(xs), 0.8)
    core.cables_along(fx, [P(px, STREET_Y + 9.5) for px in xs],
                      [4.2] * len(xs), 0.8)

    # ground clutter: crates, barrels, wagons, scrap
    for i in range(30):
        px = rr.uniform(90, 1000)
        side = rr.choice((1, -1))
        py = STREET_Y + side * rr.uniform(8.5, 13.0)
        if rr.random() < 0.5:
            put(col, "TOWN_CRATE_%02d" % i, "SM_Crate", px, py, 0.0,
                rr.uniform(0, 360), rr.uniform(0.8, 1.25))
        elif rr.random() < 0.75:
            put(col, "TOWN_BARREL_%02d" % i, "SM_BurnBarrel", px, py, 0.0,
                rr.uniform(0, 360), 1.0)
        else:
            put(col, "TOWN_SCRAP_%02d" % i, "SM_MechScrap", px, py, 0.0,
                rr.uniform(0, 360), 1.0)

    put(col, "TOWN_WAGON", "SM_Wagon", 762, 300, 0.0, -18.0, 1.0)
    put(col, "TOWN_WAGON2", "SM_Wagon", 300, 316, 0.0, 164.0, 1.0)
    put(col, "TOWN_BURN", "SM_BurnBarrel", 960, 290, 0.0, 0.0, 1.0)
    point_light(fx, "L_TOWN_BURN", (*P(960, 290), 1.2), 45.0,
                (1.0, 0.45, 0.15), 0.6, False)
    put(col, "TOWN_ALTAR_S", "SM_Barricade_Scrap", 660, 306, 0.0, 12.0, 1.0)

    # cables lying across the street (the kit's ground bundles)
    for i, (px, yaw) in enumerate(((200, 10.0), (350, -8.0), (500, 12.0),
                                   (650, -6.0), (800, 9.0), (950, -7.0))):
        put(col, "TOWN_CABLE%d" % i, "SM_CableBundle", px, STREET_Y + 2, 0.28,
            yaw, 1.0)


def build(col, fx):
    build_street(col, fx)
