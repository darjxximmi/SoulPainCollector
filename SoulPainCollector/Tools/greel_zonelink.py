# Insert NotifyZone between Call On Enemy Died and Destroy Actor in the enemy's death path.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
E = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel"
G = E + ":EventGraph"
CALL = G + ".K2Node_CallDelegate_0"
DEST = G + ".K2Node_CallFunction_14"

m.init()
created = m.call(B, "create_node", {"graph": {"refPath": G}, "type_id": "CallFunction|NotifyZone",
                                    "pos": {"x": 120, "y": 520}})
print("create", created[:250])
node = json.loads(created)["returnValue"]["refPath"]
pins = json.loads(m.call(B, "get_node_infos", {"nodes": [{"refPath": node}]}))["returnValue"][0]
ex = [p["pin_id"] for p in pins["input_pins"] if p["name"] == "execute"][0]
th = [p["pin_id"] for p in pins["output_pins"] if p["name"] == "then"][0]
print("break", m.call(B, "break_pins", {
    "output_pin": {"direction": "EGPD_Output", "index_id": 0, "node": {"refPath": CALL}},
    "input_pin": {"direction": "EGPD_Input", "index_id": 0, "node": {"refPath": DEST}},
})[:200])
print("link1", m.call(B, "connect_pins", {
    "output_pin": {"direction": "EGPD_Output", "index_id": 0, "node": {"refPath": CALL}}, "input_pin": ex})[:200])
print("link2", m.call(B, "connect_pins", {
    "output_pin": th,
    "input_pin": {"direction": "EGPD_Input", "index_id": 0, "node": {"refPath": DEST}}})[:200])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": E}})[:250])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": G}}))["returnValue"].replace("\\n", "\n")
i = d.find("OnDiedGreel")
print(d[i:i + 500])
print("save", m.call(AS, "save_assets", {"asset_paths": [E]})[:80])
