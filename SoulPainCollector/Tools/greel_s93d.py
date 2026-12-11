# 9.3 BP_LightProjectile EventGraph.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
D = "/Game/Prototype/Blueprints/Greel"
LP = D + "/BP_LightProjectile.BP_LightProjectile"
HIT = "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit1"

DSL = """(event Event|ReceiveBeginPlay
  (Game|Components|ProjectileMovement|SetVelocityinLocalSpace (Variables|Default|GetMovement) (Math|Vector|MakeVector :X 900.0 :Y 0.0 :Z 0.0))
  (Actor|SetLifeSpan self 4.0))

(event Collision|EventComponentBeginOverlap (OtherActor)
  (bind loc (Transformation|GetActorLocation self))
  (if (Actor|ActorHasTag OtherActor "Player")
    (Game|Damage|ApplyDamage OtherActor (Variables|Default|GetLightDamage) 0 self)
    (Niagara|SpawnSystemAtLocation "%s" loc)
    (Actor|DestroyActor self)
    (else
      (Niagara|SpawnSystemAtLocation "%s" loc)
      (Actor|DestroyActor self))))
""" % (HIT, HIT)

m.init()
g = {"refPath": LP + ":EventGraph"}
for t in ("EventComponentBeginOverlap", "ApplyDamage", "SpawnSystemAtLocation"):
    r = json.loads(m.call(B, "find_node_types", {"graph": g, "type_id_filter": t, "context_pins": []}))["returnValue"]
    print(t, [x for x in r if t.lower() in x.lower()][:4])

print(m.call(B, "write_graph_dsl", {"graph": g, "code": DSL}).replace("\r\n", " ")[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": LP}})[:400])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": g}))["returnValue"])
