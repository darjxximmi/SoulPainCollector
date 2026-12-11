# Remove the stray empty custom event on the boss trigger and check the boss Tick body.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
G = "/Game/Prototype/Blueprints/Greel/"
T = G + "BP_CathedralBossTrigger.BP_CathedralBossTrigger"
P = G + "BP_CathedralBoss.BP_CathedralBoss"

m.init()
for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": T + ":EventGraph"}, "title": "ActorBeginOverlap"}))["returnValue"]:
    if n["refPath"].endswith("K2Node_Event") or ":EventGraph.K2Node_" in n["refPath"] and "CustomEvent" not in n["refPath"]:
        continue
    print("del", m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})[:60])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": T}})[:150])
print("save", m.call(AS, "save_assets", {"asset_paths": [T]})[:60])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
i = d.find("(event EventTick")
print("BOSS TICK:", d[i:i + 420])
