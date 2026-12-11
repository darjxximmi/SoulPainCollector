"""Night atmosphere, lighting rig and the hero camera framing."""

import bpy

from . import core

# Framing from the earlier layout pass: camera high on +Y looking north, which
# reproduces the concept map's 3/4 top-down read.
# Fitted so the layout's anchor points reproject onto their concept-map pixels
# (mean error ~25 px on a 1600x900 frame, see Tools/blender/fit_camera.py).
CAM_LOC = (-11.2, 329.8, 502.4)
CAM_TARGET = (-1.6, 3.6, -0.1)
CAM_LENS = 80.0


def build(col):
    core.setup_world(strength=22.0, top="#5F4CA8", bottom="#2A2148", mist=0.0007)
    # cool moonlight key from the north-west
    core.sun(col, "SUN_MOON", 3.0, (0.52, 0.55, 0.96), (56, 0, -38), 7.0)
    # violet rim from the far side so mesas and roofs keep a readable edge
    core.sun(col, "SUN_RIM", 1.5, (0.6, 0.26, 0.95), (30, 0, 148), 16.0)
    # low fill from the camera side keeps the foreground readable
    core.sun(col, "SUN_FILL", 1.4, (0.74, 0.62, 0.96), (74, 0, 12), 22.0)
    # low warm bounce, cheap stand-in for lamp spill over the whole valley
    ld = bpy.data.lights.new("FILL_WARM", 'AREA')
    ld.energy = 120000.0
    ld.size = 620.0
    ld.color = (0.62, 0.5, 1.0)
    ld.use_shadow = False
    obj = bpy.data.objects.new("FILL_WARM", ld)
    obj.location = (0.0, 0.0, 95.0)
    col.objects.link(obj)
    core.aim(obj, (0.0, -10.0, 0.0))
