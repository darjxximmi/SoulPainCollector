"""Add a 'root' bone to Meshy rigs and re-export them for Unreal.

Run inside Blender (GUI or headless). For each source FBX it makes a temporary
scene, imports the rig, adds a parentless 'root' bone at the world origin,
parents every previous top-level bone to it, saves a .blend and exports the FBX.
The original scene is left untouched.
"""
import bpy
import os

OUT_DIR = r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector\ArtSource\Characters\RootBone"

RIGS = [
    (
        "CrystalMonster",
        r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\.mlai\attachments\c9530917-Meshy_AI_RiggedCrystalMonster_20261209_character_meshyrig.fbx",
    ),
    (
        "Deity",
        r"C:\Users\AumD\Downloads\Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin\Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin\Meshy_AI_RiggedCosmicDeity_20261206_character_meshyrig.fbx",
    ),
]


def make_scene(name):
    scene = bpy.data.scenes.new(name)
    bpy.context.window.scene = scene
    return scene


def add_root_bone(arm_obj):
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    ebones = arm_obj.data.edit_bones
    if "root" not in ebones:
        root = ebones.new("root")
        root.head = (0.0, 0.0, 0.0)
        root.tail = (0.0, 0.0, 20.0)
        root.roll = 0.0
        root.use_deform = False
        for eb in ebones:
            if eb.name != "root" and eb.parent is None:
                eb.parent = root
                eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    names = {b.name: (b.parent.name if b.parent else None) for b in arm_obj.data.bones}
    return names


def process(label, src):
    scene = make_scene("root_" + label)
    bpy.ops.import_scene.fbx(filepath=src)
    armatures = [o for o in scene.objects if o.type == "ARMATURE"]
    if len(armatures) != 1:
        raise RuntimeError(f"{label}: expected 1 armature, found {len(armatures)}")
    arm = armatures[0]
    before = {b.name: tuple(round(v, 4) for v in b.head_local) for b in arm.data.bones}
    hierarchy = add_root_bone(arm)

    os.makedirs(OUT_DIR, exist_ok=True)
    stem = os.path.splitext(os.path.basename(src))[0]
    fbxl = os.path.join(OUT_DIR, stem + "_rooted.fbx")
    blend = os.path.join(OUT_DIR, stem + "_rooted.blend")

    bpy.ops.object.select_all(action="DESELECT")
    for o in scene.objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=fbxl,
        use_selection=True,
        add_leaf_bones=False,
        bake_anim=False,
        mesh_smooth_type="FACE",
        path_mode="COPY",
        embed_textures=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=blend, copy=True, check_existing=False)

    print(f"[{label}] armature={arm.name} bones={len(hierarchy)} root_children="
          f"{[n for n, p in hierarchy.items() if p == 'root']}")
    print(f"[{label}] wrote {fbxl}")
    return arm.name, before, fbxl


def verify(label, before, fbxl):
    scene = make_scene("verify_" + label)
    bpy.ops.import_scene.fbx(filepath=fbxl)
    arms = [o for o in scene.objects if o.type == "ARMATURE"]
    arm = arms[0]
    names = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}
    after = {b.name: tuple(round(v, 4) for v in b.head_local) for b in arm.data.bones}
    moved = [n for n in before if before[n] != after.get(n)]
    bpy.data.scenes.remove(scene)
    bpy.context.window.scene = bpy.data.scenes[0]
    print(f"[verify {label}] bones={len(names)} root={'root' in names} "
          f"root_parent={names.get('root')} moved={moved}")
    return "root" in names and names.get("root") is None and not moved


def main():
    original = bpy.context.window.scene
    results = []
    for label, src in RIGS:
        if not os.path.exists(src):
            print(f"[{label}] MISSING {src}")
            continue
        arm_name, before, fbxl = process(label, src)
        ok = verify(label, before, fbxl)
        results.append((label, arm_name, ok))
    bpy.context.window.scene = original
    temp = [s for s in bpy.data.scenes if s.name.startswith(("root_", "verify_"))]
    for s in temp:
        bpy.data.scenes.remove(s)
    print("RESULT", results)


main()
