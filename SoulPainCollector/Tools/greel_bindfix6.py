# Try serialized property names for the Create Event node's function.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
O = "editor_toolset.toolsets.object.ObjectTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
CD = P + ":SpawnEnemy.K2Node_CreateDelegate_19"

m.init()
variants = [
    {"SelectedFunctionName": "OnEnemyDied"},
    {"SelectedFunctionName": {"name": "OnEnemyDied"}},
    {"FunctionName": {"name": "OnEnemyDied"}},
    {"SelectedFunction": "OnEnemyDied"},
]
for v in variants:
    print(json.dumps(v), "->", m.call(O, "set_properties", {"instance": {"refPath": CD}, "values": json.dumps(v)})[:200])
print("props", m.call(O, "get_properties", {"instance": {"refPath": CD}, "properties": ["SelectedFunctionName", "SelectedFunction", "FunctionName"]})[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:250])
