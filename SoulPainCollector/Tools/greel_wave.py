# Endless waves: no MaxWaves cap, zone starts itself, three enemy classes by default.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
O = "editor_toolset.toolsets.object.ObjectTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
G = "/Game/Prototype/Blueprints/Greel/"

NEXT = """(fn StartNextWave ()
  (Variables|Default|SetWave (+ (Variables|Default|GetWave) 1))
  (Variables|Default|SetWaveSize (+ (Variables|Default|GetWaveSize) 2))
  (Variables|Default|SetAliveCount 0)
  (Utilities|Time|SetTimerbyFunctionName self "SpawnWave" (Variables|Default|GetTimeBetweenWaves)))
"""

m.init()
for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": P + ":StartNextWave"}, "title": ""}))["returnValue"]:
    if "FunctionEntry" in n["refPath"]:
        continue
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})
print("nextwave", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":StartNextWave"}, "code": NEXT})[:150])
print("begin", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"},
      "code": '(event EventBeginPlay\n  (CallFunction|StartZone))\n'})[:200])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
print(d[d.find("EventBeginPlay"):][:90])

classes = [G + "BP_Enemy_Melee_A.BP_Enemy_Melee_A_C",
           G + "BP_Enemy_Melee_B.BP_Enemy_Melee_B_C",
           G + "BP_Enemy_Caster_Greel.BP_Enemy_Caster_Greel_C"]
print("classes", m.call(O, "set_properties", {
    "instance": {"refPath": G + "BP_ZoneWaveManager_Greel.Default__BP_ZoneWaveManager_Greel_C"},
    "values": json.dumps({"EnemyClasses": classes})})[:250])
print("caster", m.call(O, "set_properties", {
    "instance": {"refPath": G + "BP_Enemy_Caster_Greel.Default__BP_Enemy_Caster_Greel_C"},
    "values": json.dumps({"AttackRange": 1200, "ChargeTime": 1.0})})[:250])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:200])
print("save", m.call(AS, "save_assets", {"asset_paths": [P, G + "BP_Enemy_Caster_Greel.BP_Enemy_Caster_Greel"]})[:80])
