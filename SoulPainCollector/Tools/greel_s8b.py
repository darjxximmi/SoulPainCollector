import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"

m.init()
cdo = json.loads(m.call(B, "get_default_object", {"blueprint": {"refPath": P}}))["returnValue"]
print("cdo", cdo)
comps = json.loads(m.call(AR, "get_components", {"actor": cdo}))["returnValue"]
print([c["refPath"].split(".")[-1] for c in comps])
