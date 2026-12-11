# Deletes the guide nodes left in BP_Hero, removes the four effects, then compiles and saves.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
A = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
G = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero:EventGraph."
CDO = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero_C:"

m.init()

ev = {"refPath": G + "K2Node_CustomEvent_13"}
sub = json.loads(m.call(B, "get_connected_subgraph", {"node": ev}))["returnValue"]
print("fire subgraph", len(sub))
for x in sub:
    print(" del", x["node"]["refPath"].rsplit(".", 1)[-1],
          m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})[:80])
print(" del event", m.call(B, "delete_node", {"node": ev})[:100])

for n in ("K2Node_CallFunction_385", "K2Node_CallFunction_386", "K2Node_CallFunction_387"):
    print(" del", n, m.call(B, "delete_node", {"node": {"refPath": G + n}})[:100])

for c in ("Flash_R_GEN_VARIABLE", "Flash_L_GEN_VARIABLE", "Muzzle_L_GEN_VARIABLE", "Muzzle_R_GEN_VARIABLE"):
    print("comp", c, m.call(A, "remove_component", {"component": {"refPath": CDO + c}})[:160])

print("compile:", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:600])
print("save:", m.call(AS, "save_assets", {"asset_paths": ["/Game/Prototype/Blueprints/BP_Hero"]}))
d2 = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
print("AutoShoot left:", "AutoShoot" in d2, "| FireDualPistols left:", "FireDualPistols" in d2, "| Deactivate left:", "Deactivate" in d2)
print(d2[:220])
