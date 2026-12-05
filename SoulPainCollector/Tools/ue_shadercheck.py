import unreal
for p in ["/Game/Art/Materials/M_PixelWorldBox","/Game/Art/Materials/M_Shadow"]:
    m = unreal.EditorAssetLibrary.load_asset(p)
    unreal.MaterialEditingLibrary.recompile_material(m)
    unreal.log("[25D] recompiled " + p)
