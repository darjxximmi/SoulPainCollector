"""Render the hero shot plus detail views from Greel_Scene.blend.

    blender -b --factory-startup -noaudio --python Tools/blender/render_greel_views.py -- --shots hero,town,bazaar,arena,cathedral --res=1600x900 --samples=40
"""

import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from greel_scene import core  # noqa: E402

CX, CY, S = 800.0, 450.0, 0.18


def P(px, py):
    return (-(px - CX) * S, (py - CY) * S)


SHOTS = {
    "town": (P(520, 470) + (34.0,), P(520, 250) + (6.0,), 50.0),
    "bazaar": (P(1180, 470) + (30.0,), P(1180, 230) + (4.0,), 50.0),
    "arena": (P(1000, 320) + (33.0,), P(1000, 92) + (4.0,), 48.0),
    "cathedral": (P(1230, 880) + (44.0,), P(1235, 600) + (14.0,), 55.0),
    "zone": (P(600, 470) + (26.0,), P(560, 330) + (3.0,), 45.0),
    "road": (P(250, 470) + (18.0,), P(400, 300) + (2.0,), 40.0),
}


def parse(args):
    opts = {"shots": ["hero"], "res": (1600, 900), "samples": 40}
    for a in args:
        if a.startswith("--shots="):
            opts["shots"] = a.split("=", 1)[1].split(",")
        elif a.startswith("--res="):
            w, h = a.split("=", 1)[1].lower().split("x")
            opts["res"] = (int(w), int(h))
        elif a.startswith("--samples="):
            opts["samples"] = int(a.split("=", 1)[1])
    return opts


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = parse(args)
    bpy.ops.wm.open_mainfile(filepath=core.OUT_BLEND)
    scene = bpy.context.scene
    cam = scene.camera
    os.makedirs(core.RENDER_DIR, exist_ok=True)
    scene.render.resolution_x, scene.render.resolution_y = opts["res"]
    scene.eevee.taa_render_samples = opts["samples"]

    fittable = {"loc": tuple(cam.location), "rot": tuple(cam.rotation_euler),
                "lens": cam.data.lens}

    for shot in opts["shots"]:
        if shot == "hero":
            cam.location = fittable["loc"]
            cam.rotation_euler = fittable["rot"]
            cam.data.lens = fittable["lens"]
        else:
            loc, target, lens = SHOTS[shot]
            cam.location = loc
            core.aim(cam, target)
            cam.data.lens = lens
        path = os.path.join(core.RENDER_DIR, "greel_%s.png" % shot)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("RENDERED", path)


if __name__ == "__main__":
    main()
