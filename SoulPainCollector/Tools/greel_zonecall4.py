# Fix HandleEnemyDied with a local call, then find the death chain nodes in the enemy.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
E = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel"
Z = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"

HANDLE = """(fn HandleEnemyDied ()
  (Variables|Default|SetAliveCount (- (Variables|Default|GetAliveCount) 1))
  (if (<= (Variables|Default|GetAliveCount) 0)
    (CallFunction|StartNextWave)))
"""

m.init()
print("handle", m.call(B, "write_graph_dsl", {"graph": {"refPath": Z + ":HandleEnemyDied"}, "code": HANDLE})[:300])
print("zcompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": Z}})[:250])
print("read", json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": Z + ":HandleEnemyDied"}}))["returnValue"].replace("\\n", "\n"))
print("notify types", m.call(B, "find_node_types", {"graph": {"refPath": E + ":EventGraph"}, "type_id_filter": "NotifyZone", "context_pins": []})[:300])
nodes = json.loads(m.call(B, "find_nodes", {"graph": {"refPath": E + ":EventGraph"}, "title": ""}))["returnValue"]
print("nodes", [(n.get("title"), n["refPath"].split(".")[-1]) for n in nodes])
