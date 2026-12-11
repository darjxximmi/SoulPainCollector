# 9.4 BP_CathedralBoss event graphs: fight start, windup, pattern roll, ring, cross, adds.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
D = "/Game/Prototype/Blueprints/Greel"
BOSS = D + "/BP_CathedralBoss.BP_CathedralBoss"
LP = D + "/BP_LightProjectile.BP_LightProjectile_C"
MELEE = D + "/BP_Enemy_Melee_A.BP_Enemy_Melee_A_C"
STAR = "/Game/FreeNiagaraPack/Effects/NS_StarTrack_Medium.NS_StarTrack_Medium"

SPAWN = ('(Game|SpawnActorfromClass :Class "%s" '
         ':SpawnTransform (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation self) '
         ':Rotation (Math|Rotator|MakeRotator :Yaw (Variables|Default|GetSpinOffset))) '
         ':CollisionHandlingOverride "AlwaysSpawn" :Owner self)') % LP

DSL = """(event EventBeginPlay
  (Default|BindEventtoOnHealthChangedGreel (Variables|Default|GetHealth) (EventDispatchers|CreateEvent)))

(event Custom|StartBossFight
  (Variables|Default|SetAttacking false)
  (Utilities|Time|SetTimerbyFunctionName
    :Object self
    :FunctionName "CastWindup"
    :Time (Variables|Default|GetAttackInterval)
    :bLooping true))

(event Custom|CastWindup
  (Transformation|SetActorScale3D self (Math|Vector|MakeVector :X 1.05 :Y 1.05 :Z 1.05))
  (Niagara|SpawnSystematLocation "%s" (Transformation|GetActorLocation self))
  (Utilities|Time|SetTimerbyFunctionName
    :Object self
    :FunctionName "PickAttack"
    :Time 0.45
    :bLooping false))

(event Custom|PickAttack
  (if (== (Variables|Default|GetAttacking) false)
    (Transformation|SetActorScale3D self (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0))
    (bind r (Math|Random|RandomIntegerinRange 0 (select (Variables|Default|GetPhase2) 3 1)))
    (if (== r 0) (CallFunction|RingBurst)
      (if (== r 1) (CallFunction|SpiralBeam)
        (if (== r 2) (CallFunction|SummonAdds)
          (CallFunction|CrossLaser))))))

(event Custom|RingBurst
  (Variables|Default|SetAttacking true)
  (for i (range 0 (Variables|Default|GetRingCount))
    %s
    (Variables|Default|SetSpinOffset (+ (Variables|Default|GetSpinOffset) (/ 360.0 (Variables|Default|GetRingCount)))))
  (Variables|Default|SetSpinOffset (+ (Variables|Default|GetSpinOffset) (select (Variables|Default|GetPhase2) 23.0 17.0)))
  (Variables|Default|SetAttacking false))

(event Custom|CrossLaser
  (Variables|Default|SetAttacking true)
  (for i (range 0 4)
    %s
    (Variables|Default|SetSpinOffset (+ (Variables|Default|GetSpinOffset) 90.0)))
  (Variables|Default|SetAttacking false))

(event Custom|SummonAdds
  (Variables|Default|SetAttacking true)
  (bind enemies (Actor|GetAllActorsOfClass :ActorClass "%s"))
  (if (<= (Utilities|Array|Length enemies) 6)
    (for i (range 0 3)
      (Game|SpawnActorfromClass
        :Class "%s"
        :SpawnTransform (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation self))
        :CollisionHandlingOverride "AlwaysSpawn"
        :Owner self)))
  (Variables|Default|SetAttacking false))
""" % (STAR, SPAWN, SPAWN, D + "/BP_EnemyBase_Greel.BP_EnemyBase_Greel_C", MELEE)

m.init()
g = {"refPath": BOSS + ":EventGraph"}
print(m.call(B, "write_graph_dsl", {"graph": g, "code": DSL}).replace("\r\n", " ")[:500])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": BOSS}})[:500])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": g}))["returnValue"])
