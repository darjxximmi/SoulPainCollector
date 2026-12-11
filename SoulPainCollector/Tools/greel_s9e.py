import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_CathedralBoss.BP_CathedralBoss"
g = {"refPath": BP + ":EventGraph"}

m.init()
alln = json.loads(m.call(B, "find_nodes", {"graph": g, "title": ""}))["returnValue"]
for x in alln:
    print(x["refPath"].split(".")[-1])
bad = [x for x in alln if any(k in x["refPath"] for k in ("K2Node_AddDelegate", "K2Node_CreateDelegate"))]
print("delete", m.call(B, "delete_nodes", {"graph": g, "nodes": [{"refPath": x["refPath"]} for x in bad]})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": BP}})[:500])
