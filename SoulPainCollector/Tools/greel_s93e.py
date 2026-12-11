# 9.3 BP_LightProjectile: BeginPlay velocity/lifespan and the overlap damage.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
D = "/Game/Prototype/Blueprints/Greel"
LP = D + "/BP_LightProjectile.BP_LightProjectile"
HIT = "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit1"

DSL = """(event EventBeginPlay
  (Game|Components|ProjectileMovement|SetVelocityinLocalSpace (Variables|Default|GetMovement) (Math|Vector|MakeVector :X 900.0 :Y 0.0 :Z 0.0))
  (Actor|SetLifeSpan self 4.0))

(event OnComponentBeginOverlap(Sphere) (OverlappedComponent OtherActor OtherComp OtherBodyIndex bFromSweep SweepResult)
  (bind loc (Transformation|GetActorLocation self))
  (if (Actor|ActorHasTag OtherActor "Player")
    (Game|Damage|ApplyDamage OtherActor (Variables|Default|GetLightDamage) 0 self)
    (Niagara|SpawnSystematLocation "%s" loc)
    (Actor|DestroyActor self)
    (else
      (Niagara|SpawnSystematLocation "%s" loc)
      (Actor|DestroyActor self))))
""" % (HIT, HIT)

m.init()
g = {"refPath": LP + ":EventGraph"}
print(m.call(B, "write_graph_dsl", {"graph": g, "code": DSL}).replace("\r\n", " ")[:400])
for title in ("Event Tick", "Event Actor Begin Overlap"):
    for n in json.loads(m.call(B, "find_nodes", {"graph": g, "title": title}))["returnValue"]:
        print("delete", title, m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})[:40])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": LP}})[:400])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": g}))["returnValue"])
