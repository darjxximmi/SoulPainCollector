# Clean any partial AutoShoot/FireDualPistols nodes, recreate the events, write the finite graph.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
G = {"refPath": P + ":EventGraph"}
ENEMY = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel_C"
BULLET = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet_C"

SHOT = ('(Game|SpawnActorfromClass :Class "%s" '
        ':SpawnTransform (Math|Transform|MakeTransform '
        ':Location (Transformation|GetWorldLocation (Variables|Default|GetMuzzle%s)) '
        ':Rotation (Math|Rotator|FindLookatRotation (Transformation|GetWorldLocation (Variables|Default|GetMuzzle%s)) '
        '(Transformation|GetActorLocation (Variables|Default|GetBestTarget)))) '
        ':CollisionHandlingOverride "AlwaysSpawn" :Owner self)')

DSL = """(event Custom|AutoShoot
  (Variables|Default|SetBestDistance (Variables|Default|GetAutoRange))
  (bind _outactors (Actor|GetAllActorsOfClass :ActorClass "%s"))
  (for _array_element _outactors
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation self) (Transformation|GetActorLocation _array_element)) (Variables|Default|GetBestDistance))
      (Variables|Default|SetBestDistance (Math|Vector|Distance(Vector) (Transformation|GetActorLocation self) (Transformation|GetActorLocation _array_element)))
      (Variables|Default|SetBestTarget _array_element)))
  (if (< (Variables|Default|GetBestDistance) (Variables|Default|GetAutoRange))
    (CallFunction|FireDualPistols)))

(event Custom|FireDualPistols
  (if (Utilities|IsValid (Variables|Default|GetBestTarget))
    (if (Variables|Default|GetRightShot)
      %s
      (Components|Activation|Activate (Variables|Default|GetFlashR))
      (Variables|Default|SetRightShot false)
      (else
        %s
        (Components|Activation|Activate (Variables|Default|GetFlashL))
        (Variables|Default|SetRightShot true)))))
""" % (ENEMY, SHOT % (BULLET, "R", "R"), SHOT % (BULLET, "L", "L"))

m.init()


def wipe(ev):
    found = json.loads(m.call(B, "find_nodes", {"graph": G, "title": ev}))["returnValue"]
    for f in found:
        sub = json.loads(m.call(B, "get_connected_subgraph", {"node": f}))["returnValue"]
        for n in {x["node"]["refPath"] for x in sub}:
            m.call(B, "delete_node", {"node": {"refPath": n}})


for ev in ("AutoShoot", "FireDualPistols"):
    wipe(ev)
    print(ev, m.call(B, "add_event", {"blueprint": {"refPath": P}, "event_name": ev})[:80])

print(m.call(B, "write_graph_dsl", {"graph": G, "code": DSL}).replace("\r\n", " ")[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:80])
open("Tools/tmp_hero_dsl2.txt", "w").write(m.call(B, "read_graph_dsl", {"graph": G}))
