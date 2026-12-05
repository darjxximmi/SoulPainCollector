# Stage B: BP_Hero camera/sprite/shadow, BP_Card fixes.
import unreal

LOG = []
def P(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    unreal.log("[25D] " + s)

EAL = unreal.EditorAssetLibrary
SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary

# Sprite faces camera: camera looks along +X pitched down 45. Sprite plane = local XZ, front = local +Y.
# Roll(X)=-45, Pitch(Y)=0, Yaw(Z)=90 -> local X -> world +Y (screen right), local +Y -> (-0.71,0,0.71) (toward camera),
# local Z -> (0.71,0,0.71) (leans back, perpendicular to view): upright, not mirrored.
CARD_ROT = unreal.Rotator(roll=-45.0, pitch=0.0, yaw=90.0)

def comps(bp):
    res = {}
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h)
        o = SDL.get_object(d)
        n = str(SDL.get_variable_name(d))
        if o is not None and n not in res:
            res[n] = (h, o)
    return res

def add_comp(bp, parent_handle, cls, name):
    c = comps(bp)
    if name in c:
        P("component exists", name); return c[name][1]
    params = unreal.AddNewSubobjectParams(parent_handle=parent_handle, new_class=cls, blueprint_context=bp)
    h, fail = SUB.add_new_subobject(params)
    if not SDL.is_handle_valid(h):
        P("ADD FAILED", name, fail); return None
    SUB.rename_subobject(h, unreal.Text(name))
    o = SDL.get_object(SDL.get_data(h))
    P("added", name, type(o).__name__)
    return o

def setup_shadow(bp, root_handle, z):
    sh = add_comp(bp, root_handle, unreal.StaticMeshComponent, "Shadow")
    if not sh: return
    sh.set_editor_property("static_mesh", EAL.load_asset("/Engine/BasicShapes/Plane"))
    sh.set_editor_property("override_materials", [EAL.load_asset("/Game/Art/Materials/M_Shadow")])
    sh.set_editor_property("relative_location", unreal.Vector(0, 0, z))
    sh.set_editor_property("relative_scale3d", unreal.Vector(0.6, 0.3, 1.0))
    sh.set_editor_property("translucency_sort_priority", -1)
    sh.set_editor_property("cast_shadow", False)
    sh.set_editor_property("can_character_step_up_on", unreal.CanBeCharacterBase.ECB_NO)
    sh.set_collision_profile_name("NoCollision")
    sh.set_editor_property("can_ever_affect_navigation", False)

def finish(bp, path):
    BEL.compile_blueprint(bp)
    ok = EAL.save_loaded_asset(bp, False)
    P("compiled+saved", path, ok)

# ---------------- BP_Hero ----------------
HP = "/Game/Prototype/Blueprints/BP_Hero"
bp = EAL.load_asset(HP)
c = comps(bp)
P("hero comps", sorted(c.keys()))

arm = c["SpringArm"][1]
arm.set_editor_property("absolute_rotation", True)
arm.set_editor_property("relative_rotation", unreal.Rotator(roll=0.0, pitch=-45.0, yaw=0.0))
arm.set_editor_property("target_arm_length", 1500.0)
arm.set_editor_property("do_collision_test", False)

cam = c["Camera"][1]
cam.set_editor_property("projection_mode", unreal.CameraProjectionMode.ORTHOGRAPHIC)
cam.set_editor_property("ortho_width", 1600.0)
try:
    cam.set_editor_property("auto_calculate_ortho_planes", True)
except Exception as e:
    P("WARN auto ortho planes", e)

cap = c["CapsuleComponent"][1]
cap.set_capsule_size(28.0, 80.0)

fb = c["HeroFlipbook"][1]
fb.set_editor_property("relative_location", unreal.Vector(0, 0, -80))
fb.set_editor_property("absolute_rotation", True)
fb.set_editor_property("relative_rotation", CARD_ROT)
fb.set_collision_profile_name("NoCollision")
fb.set_editor_property("cast_shadow", False)

setup_shadow(bp, c["CapsuleComponent"][0], -79.0)
finish(bp, HP)

# verify on CDO
cdo = unreal.get_default_object(EAL.load_blueprint_class(HP))
cc = cdo.get_editor_property("capsule_component")
P("verify capsule", cc.get_unscaled_capsule_half_height(), cc.get_unscaled_capsule_radius())
c = comps(bp)
P("verify arm", c["SpringArm"][1].get_editor_property("target_arm_length"), c["SpringArm"][1].get_editor_property("relative_rotation"))
P("verify cam", c["Camera"][1].get_editor_property("projection_mode"), c["Camera"][1].get_editor_property("ortho_width"))
P("verify fb", c["HeroFlipbook"][1].get_editor_property("relative_location"), c["HeroFlipbook"][1].get_editor_property("relative_rotation"), c["HeroFlipbook"][1].get_collision_profile_name())
P("verify shadow", "Shadow" in c)

# ---------------- BP_Card (already exists at /Game/Art/Environment) ----------------
CP = "/Game/Art/Environment/BP_Card"
card = EAL.load_asset(CP)
c = comps(card)
P("card comps", sorted(c.keys()))
art = c["Art"][1]
art.set_editor_property("absolute_rotation", True)
art.set_editor_property("relative_rotation", CARD_ROT)
art.set_collision_profile_name("NoCollision")
art.set_editor_property("cast_shadow", False)
fp = c["Footprint"][1]
fp.set_editor_property("relative_location", unreal.Vector(0, 0, 50))
fp.set_box_extent(unreal.Vector(30, 30, 50))
fp.set_collision_profile_name("BlockAll")
fp.set_editor_property("hidden_in_game", True)
finish(card, CP)
P("verify card", art.get_editor_property("relative_rotation"), fp.get_unscaled_box_extent(), fp.get_collision_profile_name())

# ---------------- BP_Crystal / BP_Bullet ----------------
for n in ["BP_Crystal", "BP_Bullet"]:
    found = [a for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path("/Game", recursive=True) if str(a.asset_name) == n]
    P(n, "found" if found else "NOT IN PROJECT - skipped", [str(a.package_name) for a in found])

open(unreal.Paths.project_dir() + "Tools/stage_b_out.txt", "w").write("\n".join(LOG))
