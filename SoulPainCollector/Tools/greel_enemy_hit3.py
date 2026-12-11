# Add a plain CanHit bool (the old bCanHit name cannot be written by the graph tool) and use it.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
O = "editor_toolset.toolsets.object.ObjectTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
G = "/Game/Prototype/Blueprints/Greel/"
P = G + "BP_EnemyBase_Greel.BP_EnemyBase_Greel"

CODE = """(event Custom|HitPlayer
  (if (Variables|Default|GetCanHit)
    (Variables|Default|SetCanHit false)
    (Game|Damage|ApplyDamage (Variables|Default|GetPlayerRef) (Variables|Default|GetContactDamage))
    (Niagara|SpawnSystemAtLocation "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit2.NS_Free_Magic_Hit2" (Transformation|GetActorLocation (Variables|Default|GetPlayerRef)))
    (Utilities|FlowControl|Delay 1.0)
    (Variables|Default|SetCanHit true)))
"""

m.init()
print("var", m.call(B, "add_variable", {"blueprint": {"refPath": P}, "name": "CanHit", "type_name": "bool"})[:200])
print("vars", m.call(B, "list_variables", {"blueprint": {"refPath": P}})[:300])
print("default", m.call(O, "set_properties", {"instance": {"refPath": G + "BP_EnemyBase_Greel.Default__BP_EnemyBase_Greel_C"},
                                              "values": "{\"CanHit\": true}"})[:200])
print("body", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": CODE})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
i = d.find("HitPlayer")
print(d[i:i + 480])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:60])
