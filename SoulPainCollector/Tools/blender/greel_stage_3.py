"""Stage 3: the shared zone base and the props for the three enemy zones."""

import math


def rebuild_watchtower():
    remove_asset("SM_WatchTower")
    _watch_tower()
    save()
    report()


def stage_3():
    ensure_dirs()
    _zone_base()
    _wagon()
    _burn_barrel()
    _barricade()
    _crate()
    _watch_tower()
    _gate_broken()
    _floodlight()
    _mech_scrap()
    _sandbag_wall()
    _pillar_broken()
    _shrine_arch()
    _altar()
    save()
    report()


# ---------------------------------------------------------------- base

def _zone_base():
    disc = cyl("base", 9.0, 0.2, loc=(0, 0, 0.1), sides=32, color="M_Flagstone")
    groove = torus("groove", 8.7, 0.05, loc=(0, 0, 0.2), major_seg=64, minor_seg=8)
    boolean_diff(disc, groove)
    ring = torus("ring", 8.7, 0.03, loc=(0, 0, 0.19), major_seg=64, minor_seg=8,
                 color="M_Rune_Red")
    finish([disc, ring], "SM_Zone_Base", "ZONES", budget=2000)


# ---------------------------------------------------------------- zone 1

def _wheel(name, r, width, loc, spokes=3):
    parts = [cyl(name, r, width, loc=loc, rot=(math.radians(90), 0, 0), sides=16,
                 color="M_Metal_Rust")]
    for i in range(spokes):
        ang = math.pi * i / spokes
        spoke = cube(name + "_spoke%d" % i, (r * 1.8, width * 0.4, 0.07),
                     loc=loc, rot=(0, ang, 0), color="M_Metal_Rust")
        spoke.rotation_euler = (0, ang, 0)
        parts.append(spoke)
    return parts


def _wagon():
    parts = []
    body = cube("body", (3.0, 1.5, 1.0), loc=(0, 0, 1.2), color="M_Wood_Weathered")
    bevel(body, 0.03, 2)
    parts.append(body)
    for x in (-1.0, 1.0):
        for y in (-0.8, 0.8):
            parts += _wheel("wheel_%s_%s" % (x, y), 0.6, 0.12, (x, y, 0.6))
    canopy = cyl("canopy", 0.8, 2.4, loc=(0, 0, 2.2), rot=(0, math.radians(90), 0),
                 sides=16, color="M_Canvas_Stripe")
    cut = cube("cut", (3.2, 2.4, 1.0), loc=(0, 0, 1.7))
    boolean_diff(canopy, cut)
    parts.append(canopy)
    for x in (-1.2, 1.2):
        hoop = cube("hoop_%s" % x, (0.06, 1.7, 1.6), loc=(x, 0, 1.9), color="M_Wood_Weathered")
        parts.append(hoop)
    finish(parts, "SM_Wagon", "ZONES", budget=1000)


def _burn_barrel():
    barrel = cyl("barrel", 0.35, 0.9, loc=(0, 0, 0.45), sides=16, color="M_Metal_Rust")
    inner = cyl("inner", 0.3, 0.86, loc=(0, 0, 0.62), sides=16)
    boolean_diff(barrel, inner)
    bevel(barrel, 0.02)
    band = torus("band", 0.36, 0.02, loc=(0, 0, 0.7), major_seg=24, minor_seg=6,
                 color="M_Metal_Rust")
    finish([barrel, band], "SM_BurnBarrel", "ZONES", budget=1000)


def _barricade():
    parts = []
    for i, x in enumerate((-0.9, 0.0, 0.9)):
        plank = cube("plank_%d" % i, (1.3, 0.12, 0.3),
                     loc=(x, 0, 0.55 + i * 0.05),
                     rot=(0, math.radians(-28 if i % 2 == 0 else 24), 0),
                     color="M_Wood_Weathered")
        bevel(plank, 0.02)
        parts.append(plank)
    sheet = cube("sheet", (1.4, 0.06, 0.9), loc=(0.2, -0.25, 0.45),
                 rot=(0, math.radians(8), math.radians(6)), color="M_Metal_Corrugated")
    bevel(sheet, 0.02)
    displace(sheet, 0.02, 0.12)
    parts.append(sheet)
    finish(parts, "SM_Barricade_Scrap", "ZONES", budget=1000)


def _crate():
    box = cube("box", (1.0, 1.0, 1.0), loc=(0, 0, 0.5), color="M_Wood_Weathered")
    bevel(box, 0.03, 2)
    parts = [box]
    braces = []
    for y in (-0.5, 0.5):
        braces.append(cube("brace_x_%s" % y, (1.0, 0.06, 0.12), loc=(0, y, 0.5),
                           color="M_Wood_Weathered"))
    for x in (-0.5, 0.5):
        braces.append(cube("brace_y_%s" % x, (0.06, 1.0, 0.12), loc=(x, 0, 0.5),
                           color="M_Wood_Weathered"))
    braces.append(cube("brace_diag", (1.3, 0.05, 0.1), loc=(0, -0.5, 0.5),
                       rot=(0, math.radians(45), 0), color="M_Wood_Weathered"))
    finish(parts + braces, "SM_Crate", "ZONES", budget=1000)


def _watch_tower():
    parts = []
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6):
            post = cube("post_%s_%s" % (x, y), (0.2, 0.2, 5.0), loc=(x, y, 2.5),
                        color="M_Wood_Weathered")
            bevel(post, 0.02)
            parts.append(post)
    platform = cube("platform", (4.0, 4.0, 0.2), loc=(0, 0, 5.1), color="M_Wood_Weathered")
    bevel(platform, 0.02)
    parts.append(platform)
    rail = cube("rail", (4.0, 0.08, 0.08), loc=(0, -2.0, 5.9), color="M_Wood_Weathered")
    parts.append(rail)
    # Z-braces: a 5.95 m stick leaning 32.6 degrees spans the 3.2 m post gap
    for side in (-1, 1):
        for k, ang in enumerate((32.62, -32.62)):
            parts.append(cube("brace_x_%s_%s" % (side, k), (0.08, 0.08, 5.95),
                              loc=(side * 1.6, 0, 2.5), rot=(math.radians(ang), 0, 0),
                              color="M_Wood_Weathered"))
            parts.append(cube("brace_y_%s_%s" % (side, k), (0.08, 0.08, 5.95),
                              loc=(0, side * 1.6, 2.5), rot=(0, math.radians(ang), 0),
                              color="M_Wood_Weathered"))
    for x in (-0.35, 0.35):
        parts.append(cube("ladder_rail_%s" % x, (0.08, 0.08, 5.0),
                          loc=(x, -2.1, 2.5), color="M_Wood_Weathered"))
    rung = cube("rung", (0.8, 0.06, 0.06), loc=(0, -2.1, 0.4), color="M_Wood_Weathered")
    array(rung, 11, offset=(0, 0, 0.45))
    parts.append(rung)
    finish(parts, "SM_WatchTower", "ZONES", budget=1200)


# ---------------------------------------------------------------- zone 2

def _gate_broken():
    parts = []
    for x in (-2.5, 2.5):
        pillar = cube("pillar_%s" % x, (1.0, 1.0, 5.0), loc=(x, 0, 2.5),
                      color="M_Metal_Corrugated")
        bevel(pillar, 0.03, 2)
        parts.append(pillar)
    broken = cube("beam_a", (4.0, 0.6, 0.8), loc=(-1.3, 0, 5.0),
                  rot=(0, 0, math.radians(20)), color="M_Metal_Corrugated")
    dangling = cube("beam_b", (3.6, 0.6, 0.8), loc=(1.9, 0, 4.4),
                    rot=(0, math.radians(-14), math.radians(20)),
                    color="M_Metal_Corrugated")
    for beam in (broken, dangling):
        bevel(beam, 0.03, 2)
        parts.append(beam)
    strip = cube("strip", (4.0, 0.1, 0.1), loc=(-1.3, 0.35, 5.4),
                 rot=(0, 0, math.radians(20)), color="M_Neon_Cyan")
    parts.append(strip)
    finish(parts, "SM_Gate_Broken", "ZONES", budget=1000)


def _floodlight():
    pole = cyl("pole", 0.1, 4.0, loc=(0, 0, 2.0), sides=12, color="M_Metal_Rust")
    head = cube("head", (0.9, 0.4, 0.5), loc=(0, 0.15, 4.1), rot=(math.radians(15), 0, 0),
                color="M_Metal_Rust")
    bevel(head, 0.02)
    face = plane("face", 0.8, 0.36, loc=(0, 0.35, 4.06), rot=(math.radians(75), 0, 0),
                 color="M_Neon_Amber")
    base = cube("base", (0.5, 0.5, 0.1), loc=(0, 0, 0.05), color="M_Metal_Rust")
    finish([pole, head, face, base], "SM_Floodlight", "ZONES", budget=1000)


def _mech_scrap():
    parts = [cube("torso", (1.2, 0.8, 0.9), loc=(0, 0, 0.55), color="M_Metal_Corrugated")]
    bevel(parts[0], 0.03, 2)
    for i, (x, y, ang) in enumerate(((-0.9, 0.3, 20), (0.9, -0.2, -35), (0.2, 1.1, 70))):
        limb = cyl("limb_%d" % i, 0.16, 1.3, loc=(x, y, 0.2),
                   rot=(math.radians(85), 0, math.radians(ang)), sides=10,
                   color="M_Metal_Rust")
        parts.append(limb)
    head = cube("head", (0.4, 0.4, 0.3), loc=(0.5, 0.9, 0.3),
                rot=(0, 0, math.radians(25)), color="M_Metal_Rust")
    parts.append(head)
    finish(parts, "SM_MechScrap", "ZONES", budget=1000)


def _sandbag_wall():
    bag = sphere("bag", 0.5, loc=(0, 0, 0.1), seg=16, rings=10, color="M_Canvas_Stripe")
    bag.scale = (0.6, 0.3, 0.2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    a = array(bag, 6, offset=(0.62, 0, 0))
    b = array(bag, 2, offset=(0.31, 0, 0.2))
    b.name = "ArrayRows"
    finish([bag], "SM_Sandbag_Wall", "ZONES", budget=1000)


# ---------------------------------------------------------------- zone 3

def _pillar_broken():
    parts = []
    for i, (x, y, h) in enumerate(((0, 0, 3.4), (1.6, 0.9, 2.2), (-1.4, 1.2, 1.6))):
        col = cyl("pillar_%d" % i, 0.5, h, loc=(x, y, h / 2.0), sides=12,
                  color="M_Stone_Gothic")
        jag = cube("jag_%d" % i, (1.4, 1.4, 0.7), loc=(x, y, h),
                   rot=(math.radians(28), math.radians(-18), math.radians(35)))
        boolean_diff(col, jag)
        bevel(col, 0.02)
        parts.append(col)
    finish(parts, "SM_Pillar_Broken", "ZONES", budget=1000)


def _shrine_arch():
    parts = []
    for x in (-1.6, 1.6):
        p = cube("pier_%s" % x, (0.8, 0.8, 4.0), loc=(x, 0, 2.0), color="M_Stone_Gothic")
        bevel(p, 0.03, 2)
        parts.append(p)
    arch = cube("arch", (4.6, 0.8, 2.4), loc=(0, 0, 4.2), color="M_Stone_Gothic")
    cut_a = cyl("cut_a", 1.6, 1.0, loc=(0, 0, 4.2), rot=(math.radians(90), 0, 0), sides=24)
    boolean_diff(arch, cut_a)
    cut_b = cone("cut_b", 1.6, 3.2, loc=(0, 0, 5.4), sides=24)
    cut_b.data.transform(Matrix.Translation((0, 0, 0)))
    cut_b.location = (0, 0, 4.2)
    boolean_diff(arch, cut_b)
    bevel(arch, 0.03, 2)
    parts.append(arch)
    finish(parts, "SM_Shrine_Arch", "ZONES", budget=1500)


def _altar():
    parts = []
    steps = [(3.0, 2.2, 0.25, 0.125), (2.4, 1.8, 0.25, 0.375), (1.8, 1.4, 0.8, 0.9)]
    for i, (sx, sy, sz, z) in enumerate(steps):
        step = cube("step_%d" % i, (sx, sy, sz), loc=(0, 0, z), color="M_Stone_Gothic")
        bevel(step, 0.03, 2)
        parts.append(step)
    for i, (x, y, r, h, tilt) in enumerate(((-0.6, -0.5, 0.12, 0.9, 24),
                                            (0.55, -0.45, 0.1, 0.7, -30),
                                            (0.15, 0.55, 0.09, 0.6, 18))):
        parts.append(shard("altar_crystal_%d" % i, r, h, crystal_color(i),
                           loc=(x, y, 1.3),
                           tilt=(math.radians(tilt), math.radians(tilt * 0.5), math.radians(i * 40))))
    finish(parts, "SM_Altar", "ZONES", budget=1200)
