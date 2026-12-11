# Bullet mesh fallback and the Niagara auto-activate flag.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

O = "editor_toolset.toolsets.object.ObjectTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
HB = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet"
HP = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
MI = "/Game/FreeStylizedLaserBeamVFX/Materials/Instances/Beam/MI_Cylinder_01.MI_Cylinder_01"

m.init()
vals = {"staticMesh": "/Engine/BasicShapes/Cylinder.Cylinder",
        "overrideMaterials": [MI],
        "relativeScale3D": {"x": 0.3, "y": 0.3, "z": 0.3}}
print("mesh", m.call(O, "set_properties", {"instance": {"refPath": HB + "_C:Mesh_GEN_VARIABLE"},
                                           "values": json.dumps(vals)})[:200])
props = json.loads(m.call(O, "list_properties", {"instance": {"refPath": HP + "_C:Flash_L_GEN_VARIABLE"}}))["returnValue"]
print([p for p in props if "activ" in p.lower() or p == "asset"][:6])
print("save", m.call(AS, "save_assets", {"asset_paths": [HP, HB]})[:60])
