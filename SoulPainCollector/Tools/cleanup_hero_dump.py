# Dumps the BP_Hero event graph and its variables and components.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"

m.init()
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"]
print(d.replace("\\n", "\n"))
print("=== VARS", m.call(B, "list_variables", {"blueprint": {"refPath": P}})[:1500])
