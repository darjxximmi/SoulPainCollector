# 9.2 trigger graph: seal the arena, start the boss fight, remove the trigger.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
D = "/Game/Prototype/Blueprints/Greel"
BP = D + "/BP_CathedralBossTrigger.BP_CathedralBossTrigger"
g = {"refPath": BP + ":EventGraph"}
GATE = D + "/BP_ZoneGate.BP_ZoneGate_C"
BOSS = D + "/BP_CathedralBoss.BP_CathedralBoss_C"

DSL = """(event Collision|EventActorBeginOverlap (OtherActor)
  (if (Actor|ActorHasTag OtherActor "Player")
    (bind gateactors (Actor|GetAllActorsOfClass :ActorClass "%s"))
    (for ga gateactors
      (Rendering|SetActorHiddenInGame ga false)
      (bind meshes (Actor|GetComponentsByClass ga "/Script/Engine.StaticMeshComponent"))
      (for sm meshes
        (Collision|SetCollisionEnabled sm "QueryAndPhysics")))
    (bind bossactors (Actor|GetAllActorsOfClass :ActorClass "%s"))
    (if (> (Utilities|Array|Length bossactors) 0)
      (Class|BPCathedralBoss|StartBossFight (Utilities|Array|Get(acopy) bossactors 0)))
    (Actor|DestroyActor self)))
""" % (GATE, BOSS)

m.init()
print(m.call(B, "write_graph_dsl", {"graph": g, "code": DSL}).replace("\r\n", " ")[:500])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": BP}})[:500])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": g}))["returnValue"][:1200])
