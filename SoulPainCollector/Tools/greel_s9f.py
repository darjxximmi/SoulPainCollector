# 9.4d Remove the unused CreateEvent/bind nodes; rebuild PickAttack with the half-health phase change.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_CathedralBoss.BP_CathedralBoss"
g = {"refPath": BP + ":EventGraph"}
HP = "(Variables|Default|GetHealth)"
AREA = "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Area1.NS_Free_Magic_Area1"
CIRCLE = "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Circle1.NS_Free_Magic_Circle1"

DSL = """(event Custom|PickAttack
  (if (== (Variables|Default|GetAttacking) false)
    (Transformation|SetActorScale3D self (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0))
    (bind hp (Class|BPCHealthGreel|GetCurrentHealth %s))
    (if (<= hp (* 0.5 (Class|BPCHealthGreel|GetMaxHealth %s)))
      (if (== (Variables|Default|GetPhase2) false)
        (Variables|Default|SetPhase2 true)
        (Variables|Default|SetAttackInterval 0.22)
        (Variables|Default|SetRingCount 16)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "CastWindup" :Time 0.22 :bLooping true)
        (Niagara|SpawnSystematLocation "%s" (Transformation|GetActorLocation self))
        (Niagara|SpawnSystematLocation "%s" (Transformation|GetActorLocation self))))
    (bind r (Math|Random|RandomIntegerinRange 0 (select (Variables|Default|GetPhase2) 3 1)))
    (if (== r 0) (CallFunction|RingBurst)
      (if (== r 1) (CallFunction|SpiralBeam)
        (if (== r 2) (CallFunction|SummonAdds)
          (CallFunction|CrossLaser))))))
""" % (HP, HP, AREA, CIRCLE)

m.init()
for k in ("K2Node_AddDelegate_3", "K2Node_CreateDelegate_5"):
    print(k, m.call(B, "delete_node", {"node": {"refPath": g["refPath"] + "." + k}})[:120])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": BP}})[:400])
print(m.call(B, "write_graph_dsl", {"graph": g, "code": DSL}).replace("\r\n", " ")[:400])
print("compile2", m.call(B, "compile_blueprint", {"blueprint": {"refPath": BP}})[:400])
