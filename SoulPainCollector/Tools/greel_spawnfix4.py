# Restore the original SpawnEnemy (it compiled with its event binding) and find a tag node.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"

DSL = """(fn SpawnEnemy ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|Default|GetSpawnTag)))
  (bind _returnvalue (Game|SpawnActorfromClass (Utilities|Array|RandomArrayItem (Variables|Default|GetEnemyClasses)) (Transformation|GetActorTransform (Utilities|Array|RandomArrayItem _outactors)) "Undefined" "MultiplyWithRoot" self))
  (bind _asbp_enemy_base_greel (Utilities|Casting|CastToBP_EnemyBase_Greel _returnvalue))
  (Default|BindEventtoOnEnemyDied _asbp_enemy_base_greel (EventDispatchers|CreateEvent))
  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))
"""

m.init()
print("write", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":SpawnEnemy"}, "code": DSL})[:250])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:150])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":SpawnEnemy"}}))["returnValue"].replace("\\n", "\n")
print(d)
for q in ["Tag", "Add Tag"]:
    print("NODES", q, m.call(B, "find_node_types", {"query": q})[:600])
