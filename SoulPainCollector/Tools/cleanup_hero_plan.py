# Lists the catalogue of blueprint tools and the BP_Hero components.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
d = json.loads(m.call("", "describe_toolset", {"toolset_name": "editor_toolset.toolsets.blueprint.BlueprintTools"}))
print([t["name"] for t in d.get("tools", [])])
print("=== COMPONENTS")
print(m.call("editor_toolset.toolsets.actor.ActorTools", "get_components",
             {"actor": {"refPath": "/Game/Prototype/Blueprints/BP_Hero.Default__BP_Hero_C"}})[:2000])
