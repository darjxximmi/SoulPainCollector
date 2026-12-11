# Fix HandleEnemyDied, then discover and use the cross-blueprint node name.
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
    (Class|BPWaveManager|StartNextWave self)))
"""

m.init()
print("handle", m.call(B, "write_graph_dsl", {"graph": {"refPath": Z + ":HandleEnemyDied"}, "code": HANDLE})[:300])
print("zcompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": Z}})[:250])
types = json.loads(m.call(B, "find_node_types", {"graph": {"refPath": E + ":NotifyZone"}, "type_id_filter": "HandleEnemyDied", "context_pins": []}))["returnValue"]
print("types", types)
if types:
    node = types[0]
    NOTIFY = """(fn NotifyZone ()
  (bind _zones (Actor|GetAllActorsOfClass "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel_C"))
  (if (> (Utilities|Array|Length _zones) 0)
    (%s (Utilities|Array|Get(acopy) _zones 0))))
""" % node
    print("notify", m.call(B, "write_graph_dsl", {"graph": {"refPath": E + ":NotifyZone"}, "code": NOTIFY})[:300])
print("vars", m.call(B, "list_variables", {"blueprint": {"refPath": E}})[:300])
print("ecompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": E}})[:250])
