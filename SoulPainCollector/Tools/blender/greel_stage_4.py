"""Stage 4: the modular cyberpunk-western town kit."""

import math


def stage_4():
    ensure_dirs()
    _saloon()
    _shop()
    _workshop()
    _tower()
    _boardwalk()
    _awning()
    _neon_bull()
    _holo_billboard()
    _water_tower()
    _sat_dish()
    _cable_bundle()
    save()
    report()


# ---------------------------------------------------------------- facades

def rebuild_saloon():
    remove_asset("SM_Town_Saloon_A")
    _saloon()
    save()
    report()


def _saloon():
    body = cube("body", (10, 8, 6), loc=(0, 0, 3.0), color="M_Wood_Weathered")
    bevel(body, 0.03, 2)
    parts = [body]

    cut = cube("window", (1.2, 1.0, 1.6), loc=(-2.5, -4.0, 4.4))
    array(cut, 3, offset=(2.5, 0, 0))
    apply_mods(cut)
    boolean_diff(body, cut)

    front = cube("false_front", (10, 0.3, 8), loc=(0, -4.15, 4.0),
                 color="M_Wood_Weathered")
    notch_l = cube("notch_l", (2.2, 0.6, 2.2), loc=(-4.0, -4.15, 7.2))
    boolean_diff(front, notch_l)
    notch_r = cube("notch_r", (2.2, 0.6, 2.2), loc=(4.0, -4.15, 7.2))
    boolean_diff(front, notch_r)
    # the front wall covers the body windows, so cut the same holes through it
    front_cut = cube("front_window", (1.2, 2.0, 1.6), loc=(-2.5, -4.15, 4.4))
    array(front_cut, 3, offset=(2.5, 0, 0))
    apply_mods(front_cut)
    boolean_diff(front, front_cut)
    door_hole = cube("door_hole", (1.8, 2.0, 2.2), loc=(0, -4.15, 1.1))
    boolean_diff(front, door_hole)
    bevel(front, 0.03, 2)
    parts.append(front)

    for x in (-0.46, 0.46):
        door = cube("door_%s" % x, (0.9, 0.06, 1.6), loc=(x, -4.34, 0.8),
                    color="M_Wood_Weathered")
        bevel(door, 0.02)
        parts.append(door)

    sign = cube("sign", (4.0, 0.12, 1.0), loc=(0, -4.42, 6.4),
                color="M_Metal_Corrugated")
    parts.append(sign)
    neon = cube("neon", (3.6, 0.05, 0.12), loc=(0, -4.49, 6.4), color="M_Neon_Pink")
    parts.append(neon)
    for i, x in enumerate((-4.2, 4.2)):
        post = cyl("porch_post_%d" % i, 0.09, 3.2, loc=(x, -4.9, 1.6), sides=10,
                   color="M_Wood_Weathered")
        parts.append(post)
    porch = cube("porch", (10, 1.2, 0.12), loc=(0, -4.6, 3.2), color="M_Wood_Weathered")
    parts.append(porch)
    finish(parts, "SM_Town_Saloon_A", "TOWN", budget=2000)


def _shop():
    body = cube("body", (7, 7, 5), loc=(0, 0, 2.5), color="M_Wood_Weathered")
    bevel(body, 0.03, 2)
    parts = [body]
    roof = cone("roof", 7.0 / math.sqrt(2.0), 1.6, loc=(0, 0, 5.8), sides=4,
                rot=(0, 0, math.radians(45)), color="M_Metal_Corrugated")
    displace(roof, 0.025, 0.18)
    bevel(roof, 0.02)
    parts.append(roof)
    door = cube("door", (1.6, 0.1, 2.4), loc=(0, -3.5, 1.2), rot=(0, math.radians(-15), 0),
                color="M_Metal_Rust")
    parts.append(door)
    sign = cube("sign", (2.6, 0.08, 0.6), loc=(0, -3.55, 3.4), color="M_Neon_Cyan")
    parts.append(sign)
    finish(parts, "SM_Town_Shop_B", "TOWN", budget=2000)


def _workshop():
    body = cube("body", (9, 10, 5), loc=(0, 0, 2.5), color="M_Metal_Corrugated")
    bevel(body, 0.03, 2)
    parts = [body]
    door_slats = cube("slat", (3.6, 0.12, 0.3), loc=(-1.8, -5.06, 0.2),
                      color="M_Metal_Rust")
    array(door_slats, 11, offset=(0, 0, 0.32))
    parts.append(door_slats)
    for x in (-2.6, 2.6):
        pipe = cyl("pipe_%s" % x, 0.2, 3.0, loc=(x, 3.0, 6.5), sides=12,
                   color="M_Metal_Rust")
        elbow = cyl("elbow_%s" % x, 0.2, 0.8, loc=(x, 3.3, 7.6),
                    rot=(math.radians(90), 0, 0), sides=12, color="M_Metal_Rust")
        parts += [pipe, elbow]
    finish(parts, "SM_Town_Workshop_C", "TOWN", budget=2000)


def _tower():
    parts = []
    steps = [(6, 6, 6, 3.0), (5, 5, 3, 7.5), (4, 4, 3, 10.5)]
    for i, (sx, sy, sz, z) in enumerate(steps):
        block = cube("block_%d" % i, (sx, sy, sz), loc=(0, 0, z),
                     color="M_Metal_Corrugated" if i % 2 == 0 else "M_Wood_Weathered")
        bevel(block, 0.03, 2)
        parts.append(block)
    mast = cyl("mast", 0.05, 4.0, loc=(0, 0, 14.0), sides=8, color="M_Metal_Rust")
    parts.append(mast)
    lamp = sphere("lamp", 0.18, loc=(0, 0, 16.1), seg=12, rings=8, color="M_Neon_Cyan")
    parts.append(lamp)
    for i in range(3):
        band = cube("band_%d" % i, (6.1, 6.1, 0.12), loc=(0, 0, 2.0 + i * 2.0),
                    color="M_Neon_Pink")
        parts.append(band)
    finish(parts, "SM_Town_Tower_D", "TOWN", budget=2000)


def _boardwalk():
    plank = cube("plank", (4, 0.2, 0.05), loc=(0, -0.99, 0.275), color="M_Wood_Weathered")
    array(plank, 10, offset=(0, 0.21, 0))
    parts = [plank]
    for x in (-1.7, 1.7):
        for y in (-0.85, 0.85):
            post = cyl("post_%s_%s" % (x, y), 0.08, 0.25, loc=(x, y, 0.125), sides=10,
                       color="M_Wood_Weathered")
            parts.append(post)
    finish(parts, "SM_Boardwalk_4m", "TOWN", budget=1000)


def _awning():
    canvas = plane("canvas", 4.0, 1.55, loc=(0, -0.75, 3.2 - 0.2),
                   rot=(math.radians(-15), 0, 0), color="M_Canvas_Stripe")
    solidify(canvas, 0.05)
    bevel(canvas, 0.02)
    parts = [canvas]
    for x in (-1.8, 1.8):
        post = cyl("post_%s" % x, 0.05, 2.8, loc=(x, -1.45, 1.4), sides=10,
                   color="M_Metal_Rust")
        parts.append(post)
    finish(parts, "SM_Awning", "TOWN", budget=1000)


# ---------------------------------------------------------------- signs

def _neon_bull():
    horn = bezier("horn", [
        (0.0, 0, 0.0), (0.35, 0, 0.45), (0.62, 0, 0.9), (0.85, 0, 1.2),
        (0.72, 0, 1.32), (0.48, 0, 1.1),
    ], radius=0.03, color="M_Neon_Pink")
    horn = to_mesh(horn)
    mirror(horn, 'X')
    apply_mods(horn)

    plate = cube("plate", (2.0, 0.1, 1.5), loc=(0, 0.12, 0.75), color="M_Metal_Rust")
    bevel(plate, 0.02)
    finish([horn, plate], "SM_NeonSign_Bull", "TOWN", budget=1000)


def _holo_billboard():
    parts = []
    w, h, d = 4.0, 3.0, 0.2
    for name, size, loc in (
        ("top", (w, d, 0.2), (0, 0, h - 0.1)),
        ("bottom", (w, d, 0.2), (0, 0, 0.1)),
        ("left", (0.2, d, h), (-w / 2 + 0.1, 0, h / 2)),
        ("right", (0.2, d, h), (w / 2 - 0.1, 0, h / 2)),
    ):
        frame = cube("frame_" + name, size, loc=loc, color="M_Metal_Corrugated")
        bevel(frame, 0.02)
        parts.append(frame)
    screen = plane("screen", w - 0.4, h - 0.4, loc=(0, 0, h / 2),
                   rot=(math.radians(90), 0, 0), color="M_Neon_Cyan")
    parts.append(screen)
    for x in (-1.4, 1.4):
        pole = cyl("pole_%s" % x, 0.1, 1.0, loc=(x, 0, -0.5), sides=12,
                   color="M_Metal_Rust")
        parts.append(pole)
    for obj in parts:
        obj.location = (obj.location.x, obj.location.y, obj.location.z + 1.0)
    finish(parts, "SM_HoloBillboard", "TOWN", budget=1000)


# ---------------------------------------------------------------- utility

def _water_tower():
    parts = []
    tank = cyl("tank", 1.4, 2.5, loc=(0, 0, 5.75), sides=20, color="M_Metal_Rust")
    bevel(tank, 0.02)
    parts.append(tank)
    roof = cone("roof", 1.55, 1.0, loc=(0, 0, 7.5), sides=20, color="M_Metal_Corrugated")
    parts.append(roof)
    for x in (-1.1, 1.1):
        for y in (-1.1, 1.1):
            leg = cube("leg_%s_%s" % (x, y), (0.2, 0.2, 4.5), loc=(x, y, 2.25),
                       color="M_Metal_Rust")
            parts.append(leg)
    for i, (ax, ay, rot) in enumerate(((0, 1.1, 0), (0, -1.1, 0), (1.1, 0, 90), (-1.1, 0, 90))):
        brace = cube("brace_%d" % i, (2.6, 0.08, 0.08),
                     loc=(ax, ay, 2.2), rot=(0, math.radians(38), math.radians(rot)),
                     color="M_Metal_Rust")
        brace2 = cube("brace2_%d" % i, (2.6, 0.08, 0.08),
                      loc=(ax, ay, 2.2), rot=(0, math.radians(-38), math.radians(rot)),
                      color="M_Metal_Rust")
        parts += [brace, brace2]
    finish(parts, "SM_WaterTower", "TOWN", budget=2000)


def _sat_dish():
    dish = sphere("dish", 0.6, seg=24, rings=14, color="M_Metal_Corrugated")
    cut = cube("cut", (1.4, 1.4, 0.6), loc=(0, 0, -0.3))
    boolean_diff(dish, cut)
    solidify(dish, 0.03)
    dish.rotation_euler = (math.radians(-35), 0, 0)
    dish.location = (0, 0, 1.0)
    arm = cyl("arm", 0.06, 1.0, loc=(0, 0, 0.5), sides=10, color="M_Metal_Rust")
    feed = sphere("feed", 0.07, loc=(0, -0.45, 1.35), seg=10, rings=6,
                  color="M_Neon_Amber")
    finish([dish, arm, feed], "SM_SatDish", "TOWN", budget=1000)


def _cable_bundle():
    curve = bezier("cable", [(-5, 0, 6.0), (-2.5, 0, 5.4), (0, 0, 5.2), (2.5, 0, 5.5), (5, 0, 6.0)],
                   radius=0.04, color="M_Rubber_Black")
    obj = to_mesh(curve)
    bevel(obj, 0.01)
    finish([obj], "SM_CableBundle", "TOWN", budget=1000)
