# Set the component and CDO defaults the guide asks for (ObjectTools).
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

O = "editor_toolset.toolsets.object.ObjectTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
HB = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet"
HP = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
GLOW = "/Game/FreeStylizedLaserBeamVFX/Meshes/Glow.Glow"
MI = "/Game/FreeStylizedLaserBeamVFX/Materials/Instances/Beam/MI_Cylinder_01.MI_Cylinder_01"
NS = "/Game/FreeStylizedLaserBeamVFX/VFX/MuzzleFlash/NS_MuzzleFlash_02.NS_MuzzleFlash_02"

SETS = [
    (HB + "_C:Sphere_GEN_VARIABLE", {"sphereRadius": 12}),
    (HB + "_C:Movement_GEN_VARIABLE", {"initialSpeed": 3000, "projectileGravityScale": 0}),
    (HB + "_C:Mesh_GEN_VARIABLE", {"staticMesh": GLOW, "overrideMaterials": [MI]}),
    (HB + ".Default__BP_HeroBullet_C", {"Damage": 10}),
    (HP + "_C:Muzzle_GEN_VARIABLE", None),   # placeholder replaced below
]

m.init()
for inst, vals in [
    (HB + "_C:Sphere_GEN_VARIABLE", {"sphereRadius": 12}),
    (HB + "_C:Movement_GEN_VARIABLE", {"initialSpeed": 3000, "projectileGravityScale": 0}),
    (HB + "_C:Mesh_GEN_VARIABLE", {"staticMesh": GLOW, "overrideMaterials": [MI]}),
    (HB + ".Default__BP_HeroBullet_C", {"Damage": 10}),
    (HP + "_C:MuzzleL_GEN_VARIABLE", {"relativeLocation": {"x": 40, "y": -20, "z": 0}}),
    (HP + "_C:MuzzleR_GEN_VARIABLE", {"relativeLocation": {"x": 40, "y": 20, "z": 0}}),
    (HP + "_C:FlashL_GEN_VARIABLE", {"asset": NS, "autoActivate": False}),
    (HP + "_C:FlashR_GEN_VARIABLE", {"asset": NS, "autoActivate": False}),
]:
    r = m.call(O, "set_properties", {"instance": {"refPath": inst}, "values": json.dumps(vals)})
    print(inst.split(":")[-1], r[:120])

# Muzzles follow the sprite.
for muzzle in ("MuzzleL", "MuzzleR"):
    print("parent", muzzle, m.call(AR, "set_parent_component",
          {"component": {"refPath": HP + "_C:" + muzzle + "_GEN_VARIABLE"},
           "parent": {"refPath": HP + "_C:HeroFlipbook_GEN_VARIABLE"}})[:100])

print("editable", m.call(B, "set_variable_instance_editable",
      {"blueprint": {"refPath": HB}, "variable_name": "Damage", "instance_editable": True})[:150])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": HP}})[:200])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": HB}})[:200])
print("save", m.call(AS, "save_assets", {"asset_paths": [HP, HB]})[:80])
