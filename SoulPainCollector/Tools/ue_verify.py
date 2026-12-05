# Final check: compile touched blueprints, load new assets and the new level, report problems.
import unreal
LOG = []
def P(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); unreal.log("[25D] " + s)
EAL = unreal.EditorAssetLibrary
for bp in ["/Game/Prototype/Blueprints/BP_Hero", "/Game/Art/Environment/BP_Card", "/Game/Prototype/Blueprints/GM_Prototype"]:
    b = EAL.load_asset(bp)
    unreal.BlueprintEditorLibrary.compile_blueprint(b)
    st = b.get_editor_property("status") if hasattr(b, "status") else None
    try:
        st = b.get_editor_property("status")
    except Exception:
        pass
    P("BP", bp, "status", st)
for p in ["/Game/Art/Materials/M_PixelWorld", "/Game/Art/Materials/M_Shadow", "/Game/Art/Materials/MI_Floor", "/Game/Art/Materials/MI_Wall",
          "/Game/Art/FX/FB_Crystal", "/Game/Art/FX/FB_MuzzleFlash", "/Game/Art/FX/SPR_Bullet", "/Game/Art/Environment/SPR_Rock_Crystal"]:
    P("asset", p, "OK" if EAL.load_asset(p) else "MISSING")
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/Maps/L_World25D")
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
cards = [a for a in acts if a.get_actor_label().startswith("Card_")]
P("level actors", len(acts), "cards", len(cards))
for a in cards[:2]:
    art = a.get_components_by_class(unreal.PaperSpriteComponent)[0]
    P(" card", a.get_actor_label(), art.get_sprite().get_name() if art.get_sprite() else None, art.get_editor_property("relative_rotation"), a.get_components_by_class(unreal.BoxComponent)[0].get_unscaled_box_extent())
open(unreal.Paths.project_dir() + "Tools/verify_out.txt", "w").write("\n".join(LOG))
