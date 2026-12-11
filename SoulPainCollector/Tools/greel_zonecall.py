# Step 1: give the enemy a ZoneRef variable and look up the node names we need.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
E = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel"
Z = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"

m.init()
print("var", m.call(B, "add_object_variable", {
    "blueprint": {"refPath": E},
    "name": "ZoneRef",
    "object_class": {"refPath": "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel_C"},
})[:300])
print("vars", m.call(B, "list_variables", {"blueprint": {"refPath": E}})[:300])
for f in ["SetZoneRef", "OnEnemyDied", "NotifyZone"]:
    print(f, m.call(B, "find_node_types", {"graph": {"refPath": E + ":EventGraph"}, "type_id_filter": f, "context_pins": []})[:500])
for f in ["SetZoneRef"]:
    print("zone", f, m.call(B, "find_node_types", {"graph": {"refPath": Z + ":SpawnEnemy"}, "type_id_filter": f, "context_pins": []})[:400])
