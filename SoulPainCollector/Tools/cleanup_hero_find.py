# Finds the remaining guide nodes in BP_Hero by title.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"

m.init()
for title in ("Deactivate", "Set Timer by Function Name", "FireDualPistols", "Activate", "SpawnActorBPHeroBullet"):
    r = m.call(B, "find_nodes", {"graph": {"refPath": P + ":EventGraph"}, "title": title})
    print(title, "->", r[:600])
