# Connect the existing CreateDelegate node to the AddDelegate delegate pin.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
G = {"refPath": P + ":SpawnEnemy"}

m.init()
d = json.loads(m.call(None, "describe_toolset", {"toolset_name": B}))
for t in d["tools"]:
    if t["name"].split(".")[-1] in ("connect_pins", "get_node_infos"):
        print(t["name"].split(".")[-1], t["description"][:300])
        print(json.dumps(t["inputSchema"])[:900])

cd = {"refPath": G["refPath"] + ".K2Node_CreateDelegate_19"}
ad = {"refPath": G["refPath"] + ".K2Node_AddDelegate_23"}
print("CD", m.call(B, "get_node_infos", {"nodes": [cd]})[:900])
print("AD", m.call(B, "get_node_infos", {"nodes": [ad]})[:900])
