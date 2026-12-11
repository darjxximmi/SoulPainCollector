# 9.2b ArmBossTrigger in the director + save all finished assets.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
D = "/Game/Prototype/Blueprints/Greel"
DIR = D + "/BP_WaveDirector_Greel.BP_WaveDirector_Greel"
TRIG = D + "/BP_CathedralBossTrigger.BP_CathedralBossTrigger_C"

DSL = """(fn ArmBossTrigger ()
  (bind trigs (Actor|GetAllActorsOfClass :ActorClass "%s"))
  (for at trigs
    (bind cols (Actor|GetComponentsByClass at "/Script/Engine.SphereComponent"))
    (for sc cols
      (Collision|SetCollisionEnabled sc "QueryOnly"))))
""" % TRIG

m.init()
print(m.call(B, "write_graph_dsl", {"graph": {"refPath": DIR + ":ArmBossTrigger"}, "code": DSL})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": DIR}})[:400])
paths = [D + "/BP_CathedralBoss.BP_CathedralBoss", D + "/BP_CathedralBossTrigger.BP_CathedralBossTrigger",
         D + "/BP_LightProjectile.BP_LightProjectile", DIR]
print("save", m.call(AS, "save_assets", {"asset_paths": paths})[:200])
