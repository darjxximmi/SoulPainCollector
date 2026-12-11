# Import the rooted crystal-monster rig as SK_CrystalMonster / SKEL_CrystalMonster.
# Run through the editor MCP: python Tools/run_ue_script.py Tools/ue_import_crystal_rooted.py
import json
import unreal

FBX = (r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector"
       r"\SoulPainCollector\ArtSource\Characters\RootBone"
       r"\c9530917-Meshy_AI_RiggedCrystalMonster_20261209_character_meshyrig_rooted.fbx")
DEST = "/Game/Greel/Meshes"


def run():
    out = []
    if not unreal.SystemLibrary.file_exists(FBX):
        return {"error": "fbx missing", "fbx": FBX}

    ui = unreal.FbxImportUI()
    ui.import_mesh = True
    ui.import_skeletal_mesh = True
    ui.import_animations = False
    ui.import_textures = True
    ui.import_materials = False
    ui.import_as_skeletal = True
    ui.import_content_type = unreal.FBXImportContentType.FBXICT_SKELETAL_MESH
    ui.skeletal_mesh_import_data = unreal.FbxSkeletalMeshImportData()
    ui.skeletal_mesh_import_data.import_uniform_scale = 1.0
    ui.skeletal_mesh_import_data.convert_scene = True
    ui.skeletal_mesh_import_data.convert_scene_unit = True
    ui.skeletal_mesh_import_data.import_bone_tracks = True
    ui.skeletal_mesh_import_data.normal_import_method = \
        unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS

    task = unreal.AssetImportTask()
    task.filename = FBX
    task.destination_path = DEST
    task.destination_name = "SK_CrystalMonster"
    task.automated = True
    task.replace_existing = True
    task.save = True
    task.options = ui

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    sk = unreal.load_asset(f"{DEST}/SK_CrystalMonster")
    if not sk:
        return {"error": "import produced no skeletal mesh"}
    skel = sk.skeleton
    bones = [b.name for b in unreal.SkeletonLibrary.get_bone_names(skel)] if skel else []
    out.append({
        "imported": sk.get_name(),
        "path": f"{DEST}/SK_CrystalMonster",
        "skeleton": skel.get_name() if skel else None,
        "bone_count": len(bones),
        "has_root": "root" in bones,
        "root_children": [b for b in bones
                          if skel and unreal.SkeletonLibrary.get_parent_bone(skel, b) == "root"],
        "tris": sk.get_num_triangles() if hasattr(sk, "get_num_triangles") else None,
        "verts": sk.get_num_verts() if hasattr(sk, "get_num_verts") else None,
        "materials": [m.get_name() for m in sk.materials] if hasattr(sk, "materials") else [],
    })
    return out
