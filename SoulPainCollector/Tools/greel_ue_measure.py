# Measure the Greel kit + selected Fab meshes, and dump the existing L_Town_Greel level.
import json, unreal

EAL = unreal.EditorAssetLibrary
PROJ = unreal.Paths.project_dir()

KIT = "/Game/Greel/Meshes"
FAB = [
    "/Game/Nimikko_WesternTown/StaticMeshes", "/Game/Nimikko_WesternTown",
    "/Game/LP_RocksandCliffs", "/Game/FreePack-RocksStylized", "/Game/StylizedCrystal",
    "/Game/Gothic_props_1", "/Game/Gothic_Environment", "/Game/Ancient_Ruins", "/Game/FantasyRuins",
    "/Game/Scene_Bazaar_Vol1",
]
ARG = unreal.AssetRegistryHelpers.get_asset_registry()

out = {"kit": {}, "fab": {}, "level": {}}

def bounds_of(path):
    m = EAL.load_asset(path)
    if m is None:
        return None
    b = m.get_bounds()
    e, o = b.box_extent, b.origin
    return {"ext": [round(e.x, 1), round(e.y, 1), round(e.z, 1)],
            "org": [round(o.x, 1), round(o.y, 1), round(o.z, 1)],
            "mats": len(m.get_editor_property("static_materials"))}

# --- Greel kit (ours, cheap) ---
for a in ARG.get_assets_by_path(KIT, recursive=True):
    if str(a.asset_class_path.asset_name) != "StaticMesh":
        continue
    p = str(a.package_name)
    try:
        out["kit"][p] = bounds_of(p)
    except Exception as ex:
        out["kit"][p] = "ERR %s" % ex

# --- Fab meshes actually used by the build ---
WANT = [
    "Building_01", "Building_02", "Building_03", "Building_01_Abandoned",
    "SM_Shrub_01", "SM_Barrel_01", "SM_Crate_01", "SM_WagonWheel_01", "SM_Lantern_01",
    "BP_Lantern_01", "SM_Railing_01", "SM_RailingPole_01", "SM_PlankWall_01", "SM_Door_01",
    "sm_cliff_01", "sm_cliff_05", "sm_cliff_09", "sm_mountain_01", "sm_mountain_03",
    "sm_rock_large_01", "sm_rock_large_05", "sm_rock_flat_01", "sm_rock_clump_01",
    "SM_Rock_01", "SM_Rock_03", "SM_Rock_07",
    "SM_Crystal1", "SM_Crystal3", "SM_Crystal5", "SM_Crystals1", "SM_Crystals4", "SM_Stone1",
    "SM_Gothic_building_09", "SM_Column1", "SM_Column3", "SM_Pillar1", "SM_Arc",
    "SM_Border1", "SM_Handrails1", "SM_Steps", "SM_Gate", "SM_Block1",
    "SM_ISOA", "SM_ISOC", "SM_ISOD", "SM_ISOE", "SM_ISOI", "SM_ISOL",
    "SM_ArchA", "SM_Column_A",
    "BP_His_Baz_MarketStall_Example_01", "BP_His_Baz_MarketStall_Example_02",
    "SM_His_Baz_Stall_Frame_Wood_02", "SM_His_Baz_Stand_Wood_Worn_01",
    "SM_His_Baz_Carpet_M_01", "SM_His_Baz_Sack_Jute_Stack_01", "SM_His_Baz_Lamp_Metal_Ornate_02",
    "SM_His_Baz_Container_Basket_Wicker_S_01", "SM_His_Mug_Building_Wall_Stone_Modular_01_A",
]
roots = [r for r in FAB]
index = {}
for r in roots:
    for a in ARG.get_assets_by_path(r, recursive=False):
        index.setdefault(str(a.asset_name), str(a.package_name))
for name in WANT:
    p = index.get(name)
    if not p:
        out["fab"][name] = "NOT FOUND"
        continue
    try:
        out["fab"][name] = {"path": p, **(bounds_of(p) or {})}
    except Exception as ex:
        out["fab"][name] = {"path": p, "err": str(ex)}

# --- existing level contents ---
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.load_level("/Game/Maps/L_Town_Greel")
    actors = []
    for ac in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        loc = ac.get_actor_location()
        try:
            lbl = ac.get_actor_label()
        except Exception:
            lbl = ""
        actors.append({"cls": ac.get_class().get_name(), "lbl": lbl,
                       "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)]})
    out["level"] = {"n": len(actors), "sample": actors[:40],
                    "classes": {c: sum(1 for a in actors if a["cls"] == c) for c in set(a["cls"] for a in actors)}}
except Exception as ex:
    out["level"] = {"err": str(ex)}

open(PROJ + "Saved/greel_measure.json", "w").write(json.dumps(out, indent=1))
unreal.log("[GREEL] measured kit=%d fab=%d level=%s" % (
    len(out["kit"]), len(out["fab"]), out["level"].get("n", out["level"].get("err"))))
