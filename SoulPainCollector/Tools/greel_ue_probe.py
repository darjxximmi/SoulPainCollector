# Registry-only inventory of the imported Fab packs (no asset loading).
import json, unreal

AR = unreal.AssetRegistryHelpers.get_asset_registry()
ROOTS = [
    "/Game/Nimikko_WesternTown", "/Game/LP_RocksandCliffs", "/Game/FreePack-RocksStylized",
    "/Game/Ancient_Ruins", "/Game/FantasyRuins", "/Game/Gothic_Environment",
    "/Game/Gothic_props_1", "/Game/StylizedCrystal", "/Game/Scene_Bazaar_Vol1",
    "/Game/Fab", "/Game/ProceduralNtr_vol2", "/Game/Sci_Fi_Light", "/Game/Gothic_props",
]
OUT = {}
for root in ROOTS:
    if not unreal.EditorAssetLibrary.does_directory_exist(root):
        OUT[root] = None
        continue
    rows = []
    for a in AR.get_assets_by_path(root, recursive=True):
        rows.append([str(a.package_name), str(a.asset_name), str(a.asset_class_path.asset_name)])
    OUT[root] = rows

open(unreal.Paths.project_dir() + "Saved/greel_pack_registry.json", "w").write(json.dumps(OUT))
for k, v in OUT.items():
    unreal.log("[GREEL] %s -> %s" % (k, "MISSING" if v is None else len(v)))
