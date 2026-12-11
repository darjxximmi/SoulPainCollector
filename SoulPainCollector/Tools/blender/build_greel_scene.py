"""Build the Greel level scene.

Run headless:
    blender -b --factory-startup -noaudio --python Tools/blender/build_greel_scene.py -- [--render] [--res WxH] [--samples N] [--stages a,b]

Stages: terrain,road,town,bazaar,zones,arena,cathedral,scatter,atmos
"""

import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from greel_scene import core                      # noqa: E402
from greel_scene import terrain, road             # noqa: E402


def parse(args):
    opts = {"render": False, "res": (1920, 1080), "stages": None, "samples": 64}
    for a in args:
        if a == "--render":
            opts["render"] = True
        elif a.startswith("--res="):
            w, h = a.split("=", 1)[1].lower().split("x")
            opts["res"] = (int(w), int(h))
        elif a.startswith("--samples="):
            opts["samples"] = int(a.split("=", 1)[1])
        elif a.startswith("--stages="):
            opts["stages"] = a.split("=", 1)[1].split(",")
    return opts


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = parse(args)
    stages = opts["stages"]

    def want(name):
        return stages is None or name in stages

    core.open_kit()
    for c in list(bpy.data.collections):
        c.hide_render = True
        c.hide_viewport = True

    core.build_materials()

    level = core.collection("LEVEL")
    g_terrain = core.collection("A_TERRAIN", level)
    g_road = core.collection("B_ROAD", level)
    g_town = core.collection("C_TOWN", level)
    g_bazaar = core.collection("D_BAZAAR", level)
    g_zones = core.collection("E_ZONES", level)
    g_arena = core.collection("F_ARENA", level)
    g_fx = core.collection("G_FX", level)
    g_cath = core.collection("H_CATHEDRAL", level)

    terrain.build_terrain(g_terrain)
    road.build_roads(g_road)

    if want("town"):
        from greel_scene import town
        town.build(g_town, g_fx)
    if want("bazaar"):
        from greel_scene import bazaar
        bazaar.build(g_bazaar, g_fx)
    if want("zones"):
        from greel_scene import zones
        zones.build(g_zones, g_fx)
    if want("arena"):
        from greel_scene import arena
        arena.build(g_arena, g_fx)
    if want("cathedral"):
        from greel_scene import cathedral
        cathedral.build(g_cath, g_fx)
    if want("scatter"):
        terrain.build_scatter(g_fx)

    from greel_scene import atmos
    atmos.build(g_fx)

    camcol = core.collection("CAM")
    core.make_camera(camcol, atmos.CAM_LOC, atmos.CAM_TARGET, atmos.CAM_LENS)
    core.setup_render(opts["res"], opts["samples"])

    bpy.ops.wm.save_as_mainfile(filepath=core.OUT_BLEND)
    print("SAVED", core.OUT_BLEND)

    if opts["render"]:
        os.makedirs(core.RENDER_DIR, exist_ok=True)
        bpy.context.scene.render.filepath = core.RENDER_DIR + r"\greel_scene.png"
        bpy.ops.render.render(write_still=True)
        print("RENDERED", bpy.context.scene.render.filepath)


if __name__ == "__main__":
    main()
