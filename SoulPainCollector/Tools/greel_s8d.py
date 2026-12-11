# Delete the old AutoShoot / FireDualPistols bodies so they can be rewritten cleanly.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
G = {"refPath": "/Game/Prototype/Blueprints/BP_Hero.BP_Hero:EventGraph"}

m.init()
for ev in ("AutoShoot", "FireDualPistols"):
    found = json.loads(m.call(B, "find_nodes", {"graph": G, "title": ev}))["returnValue"]
    print(ev, found)
    if not found:
        continue
    node = found[0]
    sub = json.loads(m.call(B, "get_connected_subgraph", {"node": {"refPath": node["refPath"]}}))["returnValue"]
    print(" sub", len(sub))
    for n in sub:
        if n["refPath"] != node["refPath"]:
            print("  del", m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})[:60])
    print("  del event", m.call(B, "delete_node", {"node": {"refPath": node["refPath"]}})[:60])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"}})[:300])
