"""Add a 'root' bone to the deity walking-animation rig and re-export it for Unreal.

Unlike add_root_bone.py this keeps the animation: the imported action is stashed
on an NLA track and the export bakes animation, so the walk clip survives.
Run headless: blender -b -P add_root_bone_walk.py
"""
import bpy
import os

SRC = r"C:\Users\AumD\Downloads\Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin_Walking\Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin_Walking\Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin_Walking.fbx"
OUT_DIR = r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector\ArtSource\Characters\RootBone"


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
    return {b.name: (b.parent.name if b.parent else None) for b in arm_obj.data.bones}


def process():
    scene = bpy.data.scenes.new("root_walk")
    bpy.context.window.scene = scene
    bpy.ops.import_scene.fbx(filepath=SRC)

    arm = [o for o in scene.objects if o.type == "ARMATURE"][0]
    actions = [a.name for a in bpy.data.actions]
    before = {b.name: tuple(round(v, 4) for v in b.head_local) for b in arm.data.bones}
    hierarchy = add_root_bone(arm)

    # stash the walk action on an NLA track so the bake picks it up
    ad = arm.animation_data
    if ad and ad.action and not ad.nla_tracks:
        track = ad.nla_tracks.new()
        track.name = ad.action.name
        track.strips.new(ad.action.name, int(ad.action.frame_range[0]), ad.action)
        ad.action = None

    os.makedirs(OUT_DIR, exist_ok=True)
    stem = os.path.splitext(os.path.basename(SRC))[0]
    fbxl = os.path.join(OUT_DIR, stem + "_rooted.fbx")
    blend = os.path.join(OUT_DIR, stem + "_rooted.blend")

    bpy.ops.object.select_all(action="DESELECT")
    for o in scene.objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=fbxl,
        use_selection=True,
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=True,
        bake_anim_force_startend_keying=True,
        mesh_smooth_type="FACE",
        path_mode="COPY",
        embed_textures=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=blend, copy=True, check_existing=False)
    print(f"[walk] actions={actions} bones={len(hierarchy)} "
          f"root_children={[n for n, p in hierarchy.items() if p == 'root']}")
    print(f"[walk] wrote {fbxl} size={os.path.getsize(fbxl)}")
    return before, fbxl, actions


def verify(before, fbxl):
    scene = bpy.data.scenes.new("verify_walk")
    bpy.context.window.scene = scene
    bpy.ops.import_scene.fbx(filepath=fbxl)
    arm = [o for o in scene.objects if o.type == "ARMATURE"][0]
    names = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}
    after = {b.name: tuple(round(v, 4) for v in b.head_local) for b in arm.data.bones}
    moved = [n for n in before if before[n] != after.get(n)]
    acts = [a.name for a in bpy.data.actions]
    frames = [(a.name, tuple(round(v, 1) for v in a.frame_range)) for a in bpy.data.actions]
    print(f"[verify] bones={len(names)} root={'root' in names} root_parent={names.get('root')} "
          f"moved={moved} actions={frames}")
    ok = "root" in names and names.get("root") is None and not moved and len(acts) > 0
    bpy.data.scenes.remove(scene)
    bpy.context.window.scene = bpy.data.scenes[0]
    return ok


original = bpy.context.window.scene
before, fbxl, actions = process()
ok = verify(before, fbxl)
bpy.context.window.scene = original
for s in [s for s in bpy.data.scenes if s.name in ("root_walk", "verify_walk")]:
    bpy.data.scenes.remove(s)
print("RESULT", ok)
