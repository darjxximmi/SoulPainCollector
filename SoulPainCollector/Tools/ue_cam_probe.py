# Read the BP_Hero camera settings (projection mode, ortho width, FOV, spring arm).
import unreal

def P(*a):
    unreal.log("[CAM] " + " ".join(str(x) for x in a))

EAL = unreal.EditorAssetLibrary
SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
HP = "/Game/Prototype/Blueprints/BP_Hero"

bp = EAL.load_asset(HP)
P("bp", bp)

def comps(b):
    res = {}
    for h in SUB.k2_gather_subobject_data_for_blueprint(b):
        d = SDL.get_data(h)
        o = SDL.get_object(d)
        n = str(SDL.get_variable_name(d))
        if o is not None and n not in res:
            res[n] = o
    return res

PROPS = ["projection_mode", "ortho_width", "auto_calculate_ortho_planes",
         "ortho_near_clip_plane", "ortho_far_clip_plane", "field_of_view",
         "constrain_aspect_ratio", "aspect_ratio", "aspect_ratio_axis_constraint"]

for name, o in sorted(comps(bp).items()):
    if isinstance(o, unreal.CameraComponent):
        P("CAMERA", name)
        for p in PROPS:
            try:
                P("  ", p, o.get_editor_property(p))
            except Exception as e:
                P("  ", p, "ERR", e)
    if isinstance(o, unreal.SpringArmComponent):
        P("ARM", name, "length", o.get_editor_property("target_arm_length"))

# Value on the CDO (what the game uses)
try:
    cdo = unreal.get_default_object(EAL.load_blueprint_class(HP))
    for cp in cdo.get_components_by_class(unreal.CameraComponent):
        P("CDO cam", cp.get_name(), cp.get_editor_property("projection_mode"),
          cp.get_editor_property("ortho_width"))
except Exception as e:
    P("CDO ERR", e)
