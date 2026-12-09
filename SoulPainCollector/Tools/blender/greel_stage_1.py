"""Stage 1: shared material library and the road kit."""

import math


def stage_1():
    ensure_dirs()
    bpy.context.preferences.filepaths.save_version = 0
    clear_default_scene()
    for group in ("MATERIALS", "ROAD", "CRYSTALS", "ZONES", "TOWN", "BAZAAR", "ARENA", "CATHEDRAL"):
        collection(group)
    make_shared_materials()
    _road_straight()
    _road_curve("SM_Road_Curve_30", 30.0)
    _road_curve("SM_Road_Curve_90", 90.0)
    _fence_rail()
    _lamp_post()
    save()
    report()


# ---------------------------------------------------------------- road kit

def _road_profile(length, with_strips=True):
    """Plane 8 long x 6 wide, solidified 0.15, plus two neon edge strips."""
    parts = []
    deck = plane("deck", length, 6.0, loc=(length / 2.0, 0, 0), color="M_Dirt_Road")
    solidify(deck, 0.15, offset=-1.0)
    bevel(deck)
    parts.append(deck)
    if with_strips:
        for side, sign in (("L", 1), ("R", -1)):
            strip = cube("strip_" + side, (length, 0.1, 0.05),
                         loc=(length / 2.0, sign * 2.95, 0.025), color="M_Neon_Amber")
            bevel(strip, 0.01)
            parts.append(strip)
    return parts


def _road_straight():
    finish(_road_profile(8.0), "SM_Road_Straight_8m", "ROAD", budget=1000)


def _road_curve(name, angle_deg):
    radius = 12.0
    length = radius * math.radians(angle_deg)
    arc = arc_curve(name + "_path", radius, angle_deg, steps=6)
    parts = _road_profile(length)
    for obj in parts:
        subdivide_axis(obj, 14, 'X')
        curve_modifier(obj, arc)
    finish(parts, name, "ROAD", budget=1200)
    bpy.data.objects.remove(arc, do_unlink=True)


# ---------------------------------------------------------------- fence

def _fence_rail():
    post = cube("post", (0.12, 0.12, 1.2), loc=(-2.0, 0, 0.6), color="M_Wood_Weathered")
    a = array(post, 3, offset=(2.0, 0, 0))
    parts = [post]
    for height in (0.5, 1.0):
        rail = cube("rail_%s" % height, (4.0, 0.06, 0.1),
                    loc=(0, 0, height), color="M_Wood_Weathered")
        parts.append(rail)
    finish(parts, "SM_Fence_Rail_4m", "ROAD", budget=1000)


# ---------------------------------------------------------------- lamp post

def _lamp_post():
    pole = cyl("pole", 0.06, 3.5, loc=(0, 0, 1.75), sides=16, color="M_Metal_Rust")
    arm = cube("arm", (0.8, 0.08, 0.08), loc=(0.4, 0, 3.5), color="M_Metal_Rust")
    head = cube("head", (0.45, 0.3, 0.12), loc=(0.8, 0, 3.44), color="M_Metal_Rust")
    glow = cube("glow", (0.34, 0.22, 0.05), loc=(0.8, 0, 3.36), color="M_Neon_Amber")
    base = cube("base", (0.3, 0.3, 0.12), loc=(0, 0, 0.06), color="M_Metal_Rust")
    for obj in (pole, arm, head, base):
        bevel(obj)
    finish([pole, arm, head, glow, base], "SM_Lamp_Post", "ROAD", budget=1000)
