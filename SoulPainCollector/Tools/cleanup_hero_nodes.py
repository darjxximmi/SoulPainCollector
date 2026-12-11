# Lists every node in the BP_Hero event graph with its title.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"

m.init()
nodes = json.loads(m.call(B, "find_nodes", {"graph": {"refPath": P + ":EventGraph"}, "title": ""}))["returnValue"]
for n in nodes:
    name = n["refPath"].rsplit(":", 1)[-1]
    print(name)
print("total", len(nodes))
