# Removes the guide's auto-shoot work from BP_Hero: two events, eleven variables, four components.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
O = "editor_toolset.toolsets.object.ObjectTools"
A = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
CDO = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero_C:"

DROP_VARS = ["AutoRange", "BestDistance", "TimeSinceLastShot", "FireCooldown", "RightShot",
             "AutoRange_0", "BestDistance_0", "TimeSinceLastShot_0", "FireCooldown_0",
             "RightShot_0", "BestTarget"]
DROP_COMPONENTS = ["Flash_R_GEN_VARIABLE", "Flash_L_GEN_VARIABLE", "Muzzle_L_GEN_VARIABLE",
                   "Muzzle_R_GEN_VARIABLE"]

m.init()
dsl = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"]
dsl = dsl.replace("\\n", "\n").replace("\\r", "")

blocks = dsl.split("\n\n(event ")
kept = []
for b in blocks:
    text = b if b.startswith("event ") else "(event " + b
    if "Custom|FireDualPistols" in text.split("\n")[0]:
        print("drop FireDualPistols")
        continue
    if "Custom|EventBeginPlay" in text.split("\n")[0]:
        print("drop stray EventBeginPlay event")
        continue
    if text.split("\n")[0].startswith("event EventBeginPlay"):
        print("empty BeginPlay")
        text = "(event EventBeginPlay)"
    kept.append(text)
new_dsl = "\n\n".join(kept)
print("write:", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": new_dsl})[:300])

for v in DROP_VARS:
    print("var", v, m.call(B, "remove_variable", {"blueprint": {"refPath": P}, "name": v})[:120])

for c in DROP_COMPONENTS:
    print("comp", c, m.call(A, "remove_component", {"component": {"refPath": CDO + c}})[:120])

print("compile:", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
print("save:", m.call(AS, "save_assets", {"asset_paths": ["/Game/Prototype/Blueprints/BP_Hero"]}))
d2 = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
print("AutoShoot left:", "AutoShoot" in d2, "| FireDualPistols left:", "FireDualPistols" in d2)
print("vars:", m.call(B, "list_variables", {"blueprint": {"refPath": P}})[:900])
