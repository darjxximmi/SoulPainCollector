# Zone: HandleEnemyDied function + safe SpawnEnemy. Enemy: NotifyZone function.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
E = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel"
Z = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"

SPAWN = """(fn SpawnEnemy ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|Default|GetSpawnTag)))
  (if (> (Utilities|Array|Length _outactors) 0)
    (Variables|Default|SetSpawnMarker (Utilities|Array|RandomArrayItem _outactors))
    (else
      (Variables|Default|SetSpawnMarker self)))
  (if (<= (Utilities|Array|Length (Variables|Default|GetEnemyClasses)) 0)
    (Utilities|Array|Add (Variables|Default|GetEnemyClasses) "/Game/Prototype/Blueprints/Greel/BP_Enemy_Melee_A.BP_Enemy_Melee_A_C"))
  (bind _returnvalue (Game|SpawnActorfromClass (Utilities|Array|RandomArrayItem (Variables|Default|GetEnemyClasses)) (Transformation|GetActorTransform (Variables|Default|GetSpawnMarker)) "Undefined" "MultiplyWithRoot" self))
  (bind _asbp_enemy_base_greel (Utilities|Casting|CastToBP_EnemyBase_Greel _returnvalue))
  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))
"""

HANDLE = """(fn HandleEnemyDied ()
  (bind _self self)
  (Variables|Default|SetAliveCount (- (Variables|Default|GetAliveCount) 1))
  (if (<= (Variables|Default|GetAliveCount) 0)
    (Class|BPWaveManager|StartNextWave _self)))
"""

NOTIFY = """(fn NotifyZone ()
  (bind _zones (Actor|GetAllActorsOfClass "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel_C"))
  (if (> (Utilities|Array|Length _zones) 0)
    (Class|BPWaveManager|HandleEnemyDied (Utilities|Array|Get(acopy) _zones 0))))
"""

m.init()
print("zone fn", m.call(B, "add_function_graph", {"blueprint": {"refPath": Z}, "graph_name": "HandleEnemyDied"})[:200])
print("handle", m.call(B, "write_graph_dsl", {"graph": {"refPath": Z + ":HandleEnemyDied"}, "code": HANDLE})[:300])
print("spawn", m.call(B, "write_graph_dsl", {"graph": {"refPath": Z + ":SpawnEnemy"}, "code": SPAWN})[:300])
print("zcompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": Z}})[:300])
print("rm var", m.call(B, "remove_variable", {"blueprint": {"refPath": E}, "name": "ZoneRef"})[:150])
print("enemy fn", m.call(B, "add_function_graph", {"blueprint": {"refPath": E}, "graph_name": "NotifyZone"})[:200])
print("notify", m.call(B, "write_graph_dsl", {"graph": {"refPath": E + ":NotifyZone"}, "code": NOTIFY})[:300])
print("ecompile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": E}})[:300])
