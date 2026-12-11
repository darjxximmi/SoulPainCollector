# Boss: slow walk around the player, a real spiral volley, and a trigger that spawns him.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
G = "/Game/Prototype/Blueprints/Greel/"
P = G + "BP_CathedralBoss.BP_CathedralBoss"
T = G + "BP_CathedralBossTrigger.BP_CathedralBossTrigger"
PROJ = G + "BP_LightProjectile.BP_LightProjectile_C"

BEGIN = """(event EventBeginPlay
  (Class|CharacterMovementComponent|SetMaxWalkSpeed 150 (Variables|Character|GetCharacterMovement)))
"""

TICK = """(event EventTick (DeltaSeconds)
  (if (> (Transformation|GetDistanceTo self (Game|GetPlayerCharacter 0)) 700)
    (Pawn|Components|PawnMovement|AddInputVector (Variables|Character|GetCharacterMovement) (Math|Vector|GetUnitDirection(Vector) (Transformation|GetActorLocation self) (Transformation|GetActorLocation (Game|GetPlayerCharacter 0))))
    (else
      (Pawn|Components|PawnMovement|AddInputVector (Variables|Character|GetCharacterMovement) (Math|Vector|MakeVector 0.0 0.0 0.0)))))
"""

SPIRAL = """(event Custom|SpiralBeam
  (|SetbAttacking true)
  (for _ (range 9)
    (Game|SpawnActorBPLightProjectile "%s" (Math|Transform|MakeTransform (Transformation|GetActorLocation self) (Math|Rotator|MakeRotator 0.0 0.0 (Variables|Default|GetSpinOffset))) "AlwaysSpawn" "MultiplyWithRoot" self 0)
    (Game|SpawnActorBPLightProjectile "%s" (Math|Transform|MakeTransform (Transformation|GetActorLocation self) (Math|Rotator|MakeRotator 0.0 0.0 (+ (Variables|Default|GetSpinOffset) 180.0))) "AlwaysSpawn" "MultiplyWithRoot" self 0)
    (Variables|Default|SetSpinOffset (+ (Variables|Default|GetSpinOffset) 20.0)))
  (|SetbAttacking false))
""" % (PROJ, PROJ)

TRIGGER = """(event Collision|EventActorBeginOverlap (OtherActor)
  (if (Actor|ActorHasTag OtherActor "Player")
    (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform (Transformation|GetActorLocation self)) "AlwaysSpawn" self)
    (bind _outactors_1 (Actor|GetAllActorsOfClass "%s"))
    (if (> (Utilities|Array|Length _outactors_1) 0)
      (Class|BPCathedralBoss|StartBossFight (Utilities|Array|Get(acopy) _outactors_1)))
    (Actor|DestroyActor self)))
""" % (G + "BP_CathedralBoss.BP_CathedralBoss_C", G + "BP_CathedralBoss.BP_CathedralBoss_C")

m.init()
# Wipe EventBeginPlay / EventTick bodies on the boss.
for graph, code in (("EventGraph", BEGIN + "\n" + TICK + "\n" + SPIRAL),):
    pass
print("begin", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": BEGIN})[:250])
print("tick", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": TICK})[:250])

for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": P + ":SpiralBeam"}, "title": ""}))["returnValue"]:
    if "FunctionEntry" in n["refPath"]:
        continue
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})
print("spiral", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":SpiralBeam"}, "code": SPIRAL})[:300])
print("bosscompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])

for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": T + ":EventGraph"}, "title": "EventActorBeginOverlap"}))["returnValue"]:
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})
m.call(B, "add_event", {"blueprint": {"refPath": T}, "event_name": "ActorBeginOverlap"})
print("trigger", m.call(B, "write_graph_dsl", {"graph": {"refPath": T + ":EventGraph"}, "code": TRIGGER})[:400])
print("trigcompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": T}})[:300])
print("save", m.call(AS, "save_assets", {"asset_paths": [P, T]})[:60])
