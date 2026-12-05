import unreal, json
out = []
def P(*a):
    out.append(" ".join(str(x) for x in a))

ar = unreal.AssetRegistryHelpers.get_asset_registry()
for path in ["/Game/Prototype", "/Game/Art", "/Game/Materials", "/Game/Meshes", "/Game/Textures", "/Game/MC/Flipbooks"]:
    for a in ar.get_assets_by_path(path, recursive=True):
        if "_Sprite_" in str(a.asset_name):
            continue
        P("ASSET", a.package_name, a.asset_class_path.asset_name)

sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem) if hasattr(unreal, "SubobjectDataSubsystem") else None

def dump_bp(path):
    bp = unreal.load_asset(path)
    if not bp:
        P("MISSING", path); return
    P("== BP", path, "parent:", unreal.BlueprintEditorLibrary.get_generated_class(bp).get_super_class() if hasattr(unreal.BlueprintEditorLibrary, "get_generated_class") else "?")
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        d = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
        name = unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(d)
        extra = ""
        if isinstance(obj, unreal.SceneComponent):
            extra = " loc=%s rot=%s absRot=%s" % (obj.get_editor_property("relative_location"), obj.get_editor_property("relative_rotation"), obj.get_editor_property("absolute_rotation"))
        P("  COMP", name, type(obj).__name__, extra)
        if isinstance(obj, unreal.PaperFlipbookComponent):
            P("    flipbook", obj.get_flipbook())
        if isinstance(obj, unreal.StaticMeshComponent):
            P("    mesh", obj.get_editor_property("static_mesh"))
        if isinstance(obj, unreal.SpringArmComponent):
            P("    arm", obj.get_editor_property("target_arm_length"), obj.get_editor_property("use_pawn_control_rotation"))
        if isinstance(obj, unreal.CameraComponent):
            P("    cam", obj.get_editor_property("projection_mode"), obj.get_editor_property("ortho_width"))
        if isinstance(obj, unreal.CapsuleComponent):
            P("    capsule", obj.get_unscaled_capsule_half_height(), obj.get_unscaled_capsule_radius())

for p in ["/Game/Prototype/Blueprints/BP_Hero", "/Game/Prototype/Blueprints/GM_Prototype", "/Game/Art/Environment/BP_Card"]:
    try:
        dump_bp(p)
    except Exception as e:
        P("ERR", p, e)

# GM_Prototype CDO properties
try:
    gm = unreal.load_asset("/Game/Prototype/Blueprints/GM_Prototype")
    gc = unreal.EditorAssetLibrary.load_blueprint_class("/Game/Prototype/Blueprints/GM_Prototype")
    cdo = unreal.get_default_object(gc)
    P("GM default pawn", cdo.get_editor_property("default_pawn_class"))
except Exception as e:
    P("ERR GM", e)

# Paper2D settings
try:
    s = unreal.get_default_object(unreal.Paper2DSettings) if hasattr(unreal, "Paper2DSettings") else None
    P("Paper2DSettings", s)
except Exception as e:
    P("ERR p2d", e)

# Sprites of hero
spr = [a for a in ar.get_assets_by_path("/Game/MC/Flipbooks", recursive=True) if str(a.asset_class_path.asset_name) == "PaperSprite"]
P("hero sprites", len(spr))
if spr:
    s = spr[0].get_asset()
    for prop in ["pixels_per_unreal_unit", "pivot_mode", "source_texture", "default_material"]:
        try: P("  ", prop, s.get_editor_property(prop))
        except Exception as e: P("  ", prop, "ERR", e)

# Level L_PixelTest actors
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/L_PixelTest")
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        P("ACTOR", a.get_name(), a.get_class().get_name(), a.get_actor_location(), a.get_actor_scale3d(), a.get_actor_label())
        if isinstance(a, unreal.StaticMeshActor):
            c = a.static_mesh_component
            P("   sm", c.get_editor_property("static_mesh"), [m.get_name() if m else None for m in c.get_materials()])
        if isinstance(a, unreal.PostProcessVolume):
            P("   pp blendables", a.settings.weighted_blendables.array)
except Exception as e:
    P("ERR level", e)

open(unreal.Paths.project_dir() + "Tools/inspect_out.txt", "w").write("\n".join(out))
