# Second pass: correct object paths, try the mesh path form, set the hero component defaults.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

O = "editor_toolset.toolsets.object.ObjectTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
B = "editor_toolset.toolsets.blueprint.BlueprintTools"
HB = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet"
HP = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
MI = "/Game/FreeStylizedLaserBeamVFX/Materials/Instances/Beam/MI_Cylinder_01.MI_Cylinder_01"
NS = "/Game/FreeStylizedLaserBeamVFX/VFX/MuzzleFlash/NS_MuzzleFlash_02.NS_MuzzleFlash_02"

m.init()
for inst, vals in [
    ("/Game/Prototype/Blueprints/BP_HeroBullet.Default__BP_HeroBullet_C", {"Damage": 10}),
    (HB + "_C:Mesh_GEN_VARIABLE", {"staticMesh": "/Game/FreeStylizedLaserBeamVFX/Meshes/Glow"}),
    (HB + "_C:Mesh_GEN_VARIABLE", {"overrideMaterials": [MI]}),
    (HP + "_C:Muzzle_L_GEN_VARIABLE", {"relativeLocation": {"x": 40, "y": -20, "z": 0}}),
    (HP + "_C:Muzzle_R_GEN_VARIABLE", {"relativeLocation": {"x": 40, "y": 20, "z": 0}}),
    (HP + "_C:Flash_L_GEN_VARIABLE", {"asset": NS, "autoActivate": False}),
    (HP + "_C:Flash_R_GEN_VARIABLE", {"asset": NS, "autoActivate": False}),
]:
    r = m.call(O, "set_properties", {"instance": {"refPath": inst}, "values": json.dumps(vals)})
    print(inst.split(":")[-1], json.dumps(vals)[:45], r[:110])

for muzzle in ("Muzzle_L", "Muzzle_R"):
    print("parent", muzzle, m.call(AR, "set_parent_component",
          {"component": {"refPath": HP + "_C:" + muzzle + "_GEN_VARIABLE"},
           "parent": {"refPath": HP + "_C:HeroFlipbook_GEN_VARIABLE"}})[:100])
print("save", m.call(AS, "save_assets", {"asset_paths": [HP, HB]})[:80])
