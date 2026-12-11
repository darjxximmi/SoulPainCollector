# 9.2 BP_CathedralBossTrigger: actor + sphere, then its overlap graph.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
D = "/Game/Prototype/Blueprints/Greel"

m.init()
print(m.call(B, "create", {"asset_name": "BP_CathedralBossTrigger", "asset_type": "/Script/Engine.Actor",
                           "folder_path": D})[:300])
OWNER = {"refPath": D + "/BP_CathedralBossTrigger.BP_CathedralBossTrigger"}
print(m.call(AR, "add_component", {"owner": OWNER, "component_type": {"refPath": "/Script/Engine.SphereComponent"},
                                   "name": "Sphere"})[:200])
print(m.call(B, "compile_blueprint", {"blueprint": OWNER})[:300])
