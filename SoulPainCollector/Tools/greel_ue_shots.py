"""Render verification views of L_Greel_Map.

Uses a SceneCapture2D that renders every frame and exports from a slate tick
callback, so static meshes and shaders are fully ready before the first write.

Usage: UnrealEditor.exe <project> -ExecutePythonScript=Tools/greel_ue_shots.py
       -RenderOffscreen -unattended -nosplash
Env: GREEL_QUIT=1 to close the editor when done.
"""
import json
import os
import unreal

PROJ = unreal.Paths.project_dir()
OUT = os.path.join(PROJ, "Saved", "GreelRenders")
os.makedirs(OUT, exist_ok=True)

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES.load_level("/Game/Maps/L_Greel_Map_v2")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

W, H = 1600, 900
RT_PATH = "/Game/Greel/RT_GreelShot"

VIEWS = [
    ("topdown", (60, 20, 560), None, 76, (-90, 0)),
    ("overview", (0, -430, 300), (40, 10, 0), 78, None),
    ("town", (-84, -232, 46), (-84, -158, 12), 76, None),
    ("bazaar", (76, -150, 52), (76, -72, 8), 74, None),
    ("cathedral", (136, 44, 58), (136, 122, 14), 74, None),
    ("arena", (-96, -120, 44), (-96, -66, 6), 72, None),
    ("crystal_grove", (-140, 78, 34), (-150, 138, 6), 74, None),
]
FRAMES_PER_VIEW = 24

if unreal.EditorAssetLibrary.does_asset_exist(RT_PATH):
    unreal.EditorAssetLibrary.delete_asset(RT_PATH)
rt = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    "RT_GreelShot", "/Game/Greel", unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
rt.set_editor_property("clear_color", unreal.LinearColor(0.01, 0.005, 0.03, 1.0))
unreal.RenderingLibrary.resize_render_target2d(rt, W, H)

cap_actor = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 200 * 100))
cap = cap_actor.capture_component2d
cap.set_editor_property("texture_target", rt)
cap.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cap.set_editor_property("capture_every_frame", True)

state = {"view": 0, "frame": 0, "done": []}


def aim(i):
    name, loc, tgt, fov, rot = VIEWS[i]
    p = unreal.Vector(loc[0] * 100.0, loc[1] * 100.0, loc[2] * 100.0)
    cap.set_editor_property("fov_angle", float(fov))
    cap_actor.set_actor_location(p, False, False)
    if rot:
        cap_actor.set_actor_rotation(unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]), False)
    else:
        t = unreal.Vector(tgt[0] * 100.0, tgt[1] * 100.0, tgt[2] * 100.0)
        cap_actor.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(p, t), False)
    unreal.log("[GREELSHOT] aiming %s" % name)


def tick(delta):
    try:
        state["frame"] += 1
        i = state["view"]
        if i >= len(VIEWS):
            return
        if state["frame"] == 1:
            aim(i)
            return
        if state["frame"] < FRAMES_PER_VIEW:
            return
        name = VIEWS[i][0]
        ok = unreal.RenderingLibrary.export_render_target(world, rt, OUT, "greel_%s" % name)
        state["done"].append("%s=%s" % (name, ok))
        unreal.log("[GREELSHOT] wrote %s (ok=%s)" % (name, ok))
        state["view"] += 1
        state["frame"] = 0
        if state["view"] >= len(VIEWS):
            open(os.path.join(PROJ, "Saved", "greel_shots.json"), "w").write(json.dumps(state["done"], indent=1))
            unreal.log("[GREELSHOT] all done " + str(state["done"]))
            unreal.unregister_slate_post_tick_callback(handle)
            if os.environ.get("GREEL_QUIT") == "1":
                unreal.SystemLibrary.quit_editor()
    except Exception as e:
        unreal.log_error("[GREELSHOT] tick error %s" % e)


handle = unreal.register_slate_post_tick_callback(tick)
unreal.log("[GREELSHOT] capture armed, %d views" % len(VIEWS))
