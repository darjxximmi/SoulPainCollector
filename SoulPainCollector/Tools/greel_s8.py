# 8. Hero: muzzles/flashes, target scan and the alternating dual-pistol shot.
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
        ':Location (Transformation|GetWorldLocation (Variables|Default|GetMuzzle_%s)) '
        ':Rotation (Math|Rotator|MakeRotfromX aim)) '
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
    (bind aim (Math|Vector|vector-vector (Transformation|GetActorLocation (Variables|Default|GetBestTarget)) (Transformation|GetActorLocation self)))
    (if (Variables|Default|GetRightShot)
      %s
      (Components|Activation|Activate (Variables|Default|GetFlash_R))
      (Variables|Default|SetRightShot false)
      (else
        %s
        (Components|Activation|Activate (Variables|Default|GetFlash_L))
        (Variables|Default|SetRightShot true)))))
""" % (ENEMY, SHOT % (BULLET, "R"), SHOT % (BULLET, "L"))

BEGIN = """(event EventBeginPlay
  (Utilities|Time|SetTimerbyFunctionName
    :Object self
    :FunctionName "AutoShoot"
    :Time 0.15
    :bLooping true))
"""

m.init()
owner = {"refPath": P}
for name, cls in (("Muzzle_L", "/Script/Engine.SceneComponent"),
                  ("Muzzle_R", "/Script/Engine.SceneComponent"),
                  ("Flash_L", "/Script/Niagara.NiagaraComponent"),
                  ("Flash_R", "/Script/Niagara.NiagaraComponent")):
    print(name, m.call(AR, "add_component", {"owner": owner, "component_type": {"refPath": cls},
                                             "name": name})[:110])
for name, t in (("AutoRange", "float"), ("BestDistance", "float"),
                ("TimeSinceLastShot", "float"), ("FireCooldown", "float"), ("RightShot", "bool")):
    m.call(B, "add_variable", {"blueprint": owner, "name": name, "type_name": t})
print("objvar", m.call(B, "add_object_variable",
                       {"blueprint": owner, "name": "BestTarget", "object_class": "/Script/Engine.Actor"})[:150])
g = {"refPath": P + ":EventGraph"}
print("begin", m.call(B, "write_graph_dsl", {"graph": g, "code": BEGIN}).replace("\r\n", " ")[:200])
print("main", m.call(B, "write_graph_dsl", {"graph": g, "code": DSL}).replace("\r\n", " ")[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": owner})[:500])
