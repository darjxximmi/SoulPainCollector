# Second try at a safe SpawnEnemy: single-statement ifs, no PrintString.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"

DSL = """(fn SpawnEnemy ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|Default|GetSpawnTag)))
  (if (> (Utilities|Array|Length _outactors) 0)
    (Variables|Default|SetSpawnMarker (Utilities|Array|RandomArrayItem _outactors))
    (else
      (Variables|Default|SetSpawnMarker self)))
  (if (<= (Utilities|Array|Length (Variables|Default|GetEnemyClasses)) 0)
    (Utilities|Array|Add (Variables|Default|GetEnemyClasses) "/Game/Prototype/Blueprints/Greel/BP_Enemy_Melee_A.BP_Enemy_Melee_A_C"))
  (bind _spawn (Game|SpawnActorfromClass (Utilities|Array|RandomArrayItem (Variables|Default|GetEnemyClasses)) (Transformation|GetActorTransform (Variables|Default|GetSpawnMarker)) "Undefined" "MultiplyWithRoot" self))
  (bind _enemy (Utilities|Casting|CastToBP_EnemyBase_Greel _spawn))
  (Default|BindEventtoOnEnemyDied _enemy (EventDispatchers|CreateEvent))
  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))
"""

m.init()
print("write", m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":SpawnEnemy"}, "code": DSL})[:300])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:200])
d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":SpawnEnemy"}}))["returnValue"].replace("\\n", "\n")
print("LEN", len(d))
print(d)
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:80])
