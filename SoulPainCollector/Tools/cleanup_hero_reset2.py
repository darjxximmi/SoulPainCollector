# Rewrites the BP_Hero event graph without the guide's AutoShoot work, then removes the four effects.
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
A = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
CDO = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero_C:"

m.init()
dsl = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"]
dsl = dsl.replace("\\n", "\n").replace("\\r", "")

blocks = re.split(r"\n\n(?=\(event )", dsl)
keep = []
for b in blocks:
    head = b.split("\n", 1)[0]
    if head.startswith("(event Custom|FireDualPistols"):
        print("drop FireDualPistols")
        continue
    if head.startswith("(event Custom|EventBeginPlay"):
        print("drop stray custom event")
        continue
    if head.startswith("(event EventBeginPlay"):
        keep.append("(event EventBeginPlay)")
        continue
    keep.append(b)
new_dsl = "\n\n".join(keep)
print("blocks", len(blocks), "kept", len(keep))
print("write:", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": new_dsl})[:400])

for c in ("Flash_R_GEN_VARIABLE", "Flash_L_GEN_VARIABLE", "Muzzle_L_GEN_VARIABLE", "Muzzle_R_GEN_VARIABLE"):
    print("comp", c, m.call(A, "remove_component", {"component": {"refPath": CDO + c}})[:160])

print("compile:", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:400])
print("save:", m.call(AS, "save_assets", {"asset_paths": ["/Game/Prototype/Blueprints/BP_Hero"]}))
d2 = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
print("AutoShoot left:", "AutoShoot" in d2, "| FireDualPistols left:", "FireDualPistols" in d2)
print(d2[:200])
