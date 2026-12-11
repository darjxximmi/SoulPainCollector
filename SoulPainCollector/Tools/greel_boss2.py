# Fix the spiral event placement and the boss spawn node arguments.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
G = "/Game/Prototype/Blueprints/Greel/"
P = G + "BP_CathedralBoss.BP_CathedralBoss"
T = G + "BP_CathedralBossTrigger.BP_CathedralBossTrigger"
BOSS = G + "BP_CathedralBoss.BP_CathedralBoss_C"
PROJ = G + "BP_LightProjectile.BP_LightProjectile_C"

SPIRAL = """(event Custom|SpiralBeam
  (for _ (range 9)
    (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform (Transformation|GetActorLocation self) (Math|Rotator|MakeRotator 0.0 0.0 (Variables|Default|GetSpinOffset))) "AlwaysSpawn" "MultiplyWithRoot" self)
    (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform (Transformation|GetActorLocation self) (Math|Rotator|MakeRotator 0.0 0.0 (+ (Variables|Default|GetSpinOffset) 180.0))) "AlwaysSpawn" "MultiplyWithRoot" self)
    (Variables|Default|SetSpinOffset (+ (Variables|Default|GetSpinOffset) 20.0)))
  (Variables|Default|SetSpinOffset 0.0))
""" % (PROJ, PROJ)

TRIGGER = """(event Collision|EventActorBeginOverlap (OtherActor)
  (if (Actor|ActorHasTag OtherActor "Player")
    (Game|SpawnActorfromClass "%s" (Math|Transform|MakeTransform (Transformation|GetActorLocation self)) "AlwaysSpawn" "MultiplyWithRoot" self)
    (bind _outactors_1 (Actor|GetAllActorsOfClass "%s"))
    (if (> (Utilities|Array|Length _outactors_1) 0)
      (Class|BPCathedralBoss|StartBossFight (Utilities|Array|Get(acopy) _outactors_1)))
    (Actor|DestroyActor self)))
""" % (BOSS, BOSS)

m.init()
for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": P + ":EventGraph"}, "title": "SpiralBeam"}))["returnValue"]:
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})
print("addevent", m.call(B, "add_event", {"blueprint": {"refPath": P}, "event_name": "SpiralBeam"})[:150])
print("spiral", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": SPIRAL})[:300])
print("bosscompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:200])

for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": T + ":EventGraph"}, "title": "EventActorBeginOverlap"}))["returnValue"]:
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})
m.call(B, "add_event", {"blueprint": {"refPath": T}, "event_name": "ActorBeginOverlap"})
print("trigger", m.call(B, "write_graph_dsl", {"graph": {"refPath": T + ":EventGraph"}, "code": TRIGGER})[:400])
print("trigcompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": T}})[:300])
print("save", m.call(AS, "save_assets", {"asset_paths": [P, T]})[:60])
