# 9.4b Connect CreateEvent -> Bind Event Delegate, then name the handler EnterPhase2.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_CathedralBoss.BP_CathedralBoss"
g = {"refPath": BP + ":EventGraph"}

m.init()
binds = json.loads(m.call(B, "find_nodes", {"graph": g, "title": "Bind Event"}))["returnValue"]
creates = json.loads(m.call(B, "find_nodes", {"graph": g, "title": "Create Event"}))["returnValue"]
print("binds", [x["refPath"].split(".")[-1] for x in binds])
print("creates", [x["refPath"].split(".")[-1] for x in creates])
binfo = json.loads(m.call(B, "get_node_infos", {"nodes": [{"refPath": binds[0]["refPath"]}]}))["returnValue"][0]
cinfo = json.loads(m.call(B, "get_node_infos", {"nodes": [{"refPath": creates[0]["refPath"]}]}))["returnValue"][0]
out = [p["pin_id"] for p in cinfo["output_pins"] if p["name"] == "OutputDelegate"][0]
inn = [p["pin_id"] for p in binfo["input_pins"] if p["name"] == "Delegate"][0]
print("connect", m.call(B, "connect_pins", {"output_pin": out, "input_pin": inn})[:200])
print("name", m.call(B, "set_create_event_function",
                     {"node": {"refPath": creates[0]["refPath"]},
                      "function_name": "EnterPhase2"})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": BP}})[:600])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": g}))["returnValue"][:500])
