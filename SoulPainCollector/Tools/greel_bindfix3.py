# Connect CreateDelegate -> AddDelegate, then look up an actor tag node.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
G = P + ":SpawnEnemy"
CD = G + ".K2Node_CreateDelegate_19"
AD = G + ".K2Node_AddDelegate_23"

m.init()
ad = json.loads(m.call(B, "get_node_infos", {"nodes": [{"refPath": AD}]}))["returnValue"][0]
target_pin = None
for p in ad["input_pins"]:
    print("AD in", p["name"], p["pin_id"]["index_id"], p["type_id"])
    if p["type_id"] == "Delegate" or p["name"].lower() == "delegate":
        target_pin = p["pin_id"]
print("connect", m.call(B, "connect_pins", {
    "output_pin": {"direction": "EGPD_Output", "index_id": 0, "node": {"refPath": CD}},
    "input_pin": target_pin,
})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:200])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": G}}))["returnValue"].replace("\\n", "\n")
print([l.strip() for l in d.split("\n") if "Bind" in l])
sch = json.loads(m.call(None, "describe_toolset", {"toolset_name": B}))
for t in sch["tools"]:
    if t["name"].split(".")[-1] == "find_node_types":
        print(sorted(t["inputSchema"]["properties"].keys()))
