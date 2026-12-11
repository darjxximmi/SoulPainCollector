# Bind the Create Event node to the zone's OnEnemyDied event.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
O = "editor_toolset.toolsets.object.ObjectTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
G = P + ":SpawnEnemy"
CD = G + ".K2Node_CreateDelegate_19"

m.init()
for key in ["selectedFunctionName", "FunctionName", "functionName"]:
    r = m.call(O, "set_properties", {"instance": {"refPath": CD}, "values": json.dumps({key: "OnEnemyDied"})})
    print(key, r[:220])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
