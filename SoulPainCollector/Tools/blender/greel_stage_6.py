"""Stage 6: the boss arena courtyard pieces."""

import math


def stage_6():
    ensure_dirs()
    _arena_floor()
    _ritual_circle()
    _arena_wall()
    _arena_pillar()
    _brazier()
    _statue_knight()
    save()
    report()


def _arena_floor():
    deck = plane("deck", 60, 35, loc=(0, 0, 0), color="M_Flagstone")
    solidify(deck, 0.3, offset=-1.0)
    bevel(deck, 0.03, 2)
    finish([deck], "SM_Arena_Floor", "ARENA", budget=1500)


def _ritual_circle():
    disc = cyl("disc", 8.0, 0.02, loc=(0, 0, 0.01), sides=64, color="M_Rune_Red")
    parts = [disc]
    for radius in (7.5, 8.0):
        parts.append(torus("ring_%s" % radius, radius, 0.04, loc=(0, 0, 0.03),
                           major_seg=64, minor_seg=6, color="M_Rune_Red"))
    points = []
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        points.append((math.cos(ang) * 7.2, math.sin(ang) * 7.2, 0.04))
        inter = ang + math.pi / 8.0
        points.append((math.cos(inter) * 3.0, math.sin(inter) * 3.0, 0.04))
    star = bezier("star", points, radius=0.02, cyclic=True, color="M_Rune_Red")
    star = to_mesh(star)
    parts.append(star)
    finish(parts, "SM_Ritual_Circle", "ARENA", budget=2000)


def _arena_wall():
    body = cube("body", (4.0, 0.8, 2.5), loc=(0, 0, 1.25), color="M_Stone_Gothic")
    bevel(body, 0.03, 2)
    crenel = cube("crenel", (0.6, 0.9, 0.6), loc=(-1.7, 0, 2.8), color="M_Stone_Gothic")
    array(crenel, 5, offset=(0.85, 0, 0))
    bevel(crenel, 0.02)
    finish([body, crenel], "SM_Arena_Wall_4m", "ARENA", budget=1500)


def _arena_pillar():
    shaft = cube("shaft", (1.0, 1.0, 4.0), loc=(0, 0, 2.0), color="M_Stone_Gothic")
    bevel(shaft, 0.03, 2)
    cap = cone("cap", 0.85, 0.8, loc=(0, 0, 4.4), sides=4, rot=(0, 0, math.radians(45)),
               color="M_Stone_Gothic")
    banner = plane("banner", 0.9, 3.0, loc=(0, -0.55, 2.0), rot=(math.radians(90), 0, 0),
                   color="M_Rune_Red")
    divide_face(banner, 3)
    bm = bmesh.new()
    bm.from_mesh(banner.data)
    for v in bm.verts:
        v.co.y += math.sin(v.co.x * 3.0) * 0.06
    bm.to_mesh(banner.data)
    bm.free()
    solidify(banner, 0.02)
    finish([shaft, cap, banner], "SM_Arena_Pillar", "ARENA", budget=1500)


def _brazier():
    bowl = cyl("bowl", 0.6, 0.5, loc=(0, 0, 0.85), sides=20, color="M_Metal_Rust")
    hollow = sphere("hollow", 0.62, loc=(0, 0, 1.06), seg=20, rings=12)
    boolean_diff(bowl, hollow)
    bevel(bowl, 0.02)
    parts = [bowl]
    for i in range(3):
        ang = 2.0 * math.pi * i / 3.0
        leg = cube("leg_%d" % i, (0.1, 0.1, 0.75),
                   loc=(math.cos(ang) * 0.32, math.sin(ang) * 0.32, 0.36),
                   rot=(math.cos(ang) * 0.12, math.sin(ang) * 0.12, 0),
                   color="M_Metal_Rust")
        parts.append(leg)
    finish(parts, "SM_Brazier", "ARENA", budget=1200)


def _statue_knight():
    parts = []
    torso = cube("torso", (0.9, 0.5, 1.1), loc=(0, 0, 1.7), color="M_Stone_Gothic")
    bevel(torso, 0.03, 2)
    parts.append(torso)
    hips = cube("hips", (0.7, 0.45, 0.35), loc=(0, 0, 1.0), color="M_Stone_Gothic")
    parts.append(hips)
    for x in (-0.22, 0.22):
        leg = cyl("leg_%s" % x, 0.14, 0.95, loc=(x, 0, 0.48), sides=10,
                  color="M_Stone_Gothic")
        parts.append(leg)
    for x in (-0.55, 0.55):
        arm = cyl("arm_%s" % x, 0.12, 0.95, loc=(x, 0, 1.85), sides=10,
                  color="M_Stone_Gothic")
        parts.append(arm)
    head = sphere("head", 0.24, loc=(0, 0, 2.5), seg=16, rings=10, color="M_Stone_Gothic")
    parts.append(head)
    helmet = cone("helmet", 0.26, 0.35, loc=(0, 0, 2.68), sides=10, color="M_Stone_Gothic")
    spike = cone("spike", 0.07, 0.6, loc=(0, 0, 3.05), sides=6, color="M_Stone_Gothic")
    parts += [helmet, spike]
    blade = cube("blade", (0.16, 0.05, 1.5), loc=(0, -0.25, 1.55), color="M_Metal_Corrugated")
    tip = cone("tip", 0.09, 0.25, loc=(0, -0.25, 0.68), sides=4,
               rot=(math.radians(180), 0, math.radians(45)), color="M_Metal_Corrugated")
    guard = cube("guard", (0.55, 0.07, 0.1), loc=(0, -0.25, 2.32),
                 color="M_Metal_Corrugated")
    parts += [blade, tip, guard]
    finish(parts, "SM_Statue_Knight", "ARENA", budget=1500)
