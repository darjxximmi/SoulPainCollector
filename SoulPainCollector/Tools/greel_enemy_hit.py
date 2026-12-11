# Enemies: follow the player and hurt him on contact, with a one second gap between hits.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel"

TICK = """(fn TickMove ()
  (Utilities|IsValid (Variables|Default|GetPlayerRef)
    (:"Is Valid"
      (Pawn|Components|PawnMovement|AddInputVector (Variables|Character|GetCharacterMovement) (Math|Vector|GetUnitDirection(Vector) (Transformation|GetActorLocation self) (Transformation|GetActorLocation (Variables|Default|GetPlayerRef))))
      (if (<= (Transformation|GetDistanceTo self (Variables|Default|GetPlayerRef)) 160)
        (CallFunction|HitPlayer)))))
"""

HIT = """(event Custom|HitPlayer
  (if (|GetbCanHit)
    (|SetbCanHit false)
    (Game|Damage|ApplyDamage (Variables|Default|GetPlayerRef) (Variables|Default|GetContactDamage))
    (Niagara|SpawnSystemAtLocation "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit2.NS_Free_Magic_Hit2" (Transformation|GetActorLocation (Variables|Default|GetPlayerRef)))
    (Utilities|FlowControl|Delay 1.0)
    (|SetbCanHit true)))
"""

m.init()
for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": P + ":TickMove"}, "title": ""}))["returnValue"]:
    if "FunctionEntry" in n["refPath"]:
        continue
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})
print("tick", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":TickMove"}, "code": TICK})[:250])
print("hit", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": HIT})[:250])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"].replace("\\n", "\n")
i = d.find("HitPlayer")
print(d[i:i + 420])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:60])
