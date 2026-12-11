# Try naming the target event on the CreateEvent node.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
G = P + ":SpawnEnemy"

DSL = """(fn SpawnEnemy ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|Default|GetSpawnTag)))
  (bind _returnvalue (Game|SpawnActorfromClass (Utilities|Array|RandomArrayItem (Variables|Default|GetEnemyClasses)) (Transformation|GetActorTransform (Utilities|Array|RandomArrayItem _outactors)) "Undefined" "MultiplyWithRoot" self))
  (bind _asbp_enemy_base_greel (Utilities|Casting|CastToBP_EnemyBase_Greel _returnvalue))
  (Default|BindEventtoOnEnemyDied _asbp_enemy_base_greel (EventDispatchers|CreateEvent "OnEnemyDied"))
  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))
"""

m.init()
print("write", m.call(B, "write_graph_dsl", {"graph": {"refPath": G}, "code": DSL})[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:400])
