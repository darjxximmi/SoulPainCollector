# Remove duplicate components, then write the hero target scan and dual-pistol shot.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
ENEMY = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel_C"
BULLET = "/Game/Prototype/Blueprints/BP_HeroBullet.BP_HeroBullet_C"

SHOT = ('(Game|SpawnActorfromClass :Class "%s" '
        ':SpawnTransform (Math|Transform|MakeTransform '
        ':Location (Transformation|GetWorldLocation (Variables|Default|GetMuzzle%s)) '
        ':Rotation (Math|Rotator|FindLookatRotation (Transformation|GetWorldLocation (Variables|Default|GetMuzzle%s)) (Transformation|GetActorLocation (Variables|Default|GetBestTarget)))) '
        ':CollisionHandlingOverride "AlwaysSpawn" :Owner self)')

DSL = """(event Custom|AutoShoot
  (Variables|Default|SetBestDistance (Variables|Default|GetAutoRange))
  (bind myloc (Transformation|GetActorLocation self))
  (bind enemies (Actor|GetAllActorsOfClass :ActorClass "%s"))
  (for en enemies
    (bind d (Math|Vector|Distance(Vector) myloc (Transformation|GetActorLocation en)))
    (if (< d (Variables|Default|GetBestDistance))
      (Variables|Default|SetBestDistance d)
      (Variables|Default|SetBestTarget en)))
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
cdo = json.loads(m.call(B, "get_default_object", {"blueprint": {"refPath": P}}))["returnValue"]
comps = json.loads(m.call(AR, "get_components", {"actor": cdo}))["returnValue"]
for c in comps:
    short = c["refPath"].split(".")[-1].split(":")[-1]
    if short in ("Scene_GEN_VARIABLE", "Scene1_GEN_VARIABLE", "Niagara_GEN_VARIABLE", "Niagara1_GEN_VARIABLE"):
        print(short, m.call(AR, "remove_component", {"component": {"refPath": c["refPath"]}})[:80])

print(m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}, "code": DSL}).replace("\r\n", " ")[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:500])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:100])
