# §7.1: write the zone wave manager graphs and add the enemy-death bind.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"


def g(name):
    return {"refPath": BP + ":" + name}


def call(tool, args):
    r = m.call(B, tool, args)
    print(tool, "->", r.replace("\r\n", " ")[:220])
    return r


m.init()

START_ZONE = """(fn StartZone ()
  (Variables|Default|SetWave 1)
  (Variables|Default|SetAliveCount 0)
  (CallFunction|SpawnWave))
"""

SPAWN_WAVE = """(fn SpawnWave ()
  (for i (range 0 (Variables|Default|GetWaveSize))
    (CallFunction|SpawnEnemy)))
"""

NEXT_WAVE = """(fn StartNextWave ()
  (Variables|Default|SetWave (+ (Variables|Default|GetWave) 1))
  (if (> (Variables|Default|GetWave) (Variables|Default|GetMaxWaves))
    (Default|CallOnZoneCleared)
    (else
      (Variables|Default|SetWaveSize (+ (Variables|Default|GetWaveSize) 2))
      (Variables|Default|SetAliveCount 0)
      (Utilities|Time|SetTimerbyFunctionName
        :Object self
        :FunctionName "SpawnWave"
        :Time (Variables|Default|GetTimeBetweenWaves)
        :bLooping false))))
"""

EVENT_GRAPH = """(event Custom|OnEnemyDied
  (Variables|Default|SetAliveCount (- (Variables|Default|GetAliveCount) 1))
  (if (<= (Variables|Default|GetAliveCount) 0)
    (CallFunction|StartNextWave)))
"""

SPAWN_ENEMY = """(fn SpawnEnemy ()
  (bind enemyclass (Utilities|Array|RandomArrayItem (Variables|Default|GetEnemyClasses)))
  (bind pts (Actor|GetAllActorsWithTag (Variables|Default|GetSpawnTag)))
  (bind at (Transformation|GetActorTransform (Utilities|Array|RandomArrayItem pts)))
  (bind spawned (Game|SpawnActorfromClass :Class enemyclass :SpawnTransform at :Owner self))
  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))
"""

for name, dsl in (("StartZone", START_ZONE), ("SpawnWave", SPAWN_WAVE),
                  ("StartNextWave", NEXT_WAVE), ("EventGraph", EVENT_GRAPH),
                  ("SpawnEnemy", SPAWN_ENEMY)):
    call("write_graph_dsl", {"graph": g(name), "code": dsl})

call("compile_blueprint", {"blueprint": {"refPath": BP}})

r = json.loads(m.call(B, "find_node_types",
                      {"graph": g("SpawnEnemy"), "type_id_filter": "CastToBP_EnemyBase_Greel",
                       "context_pins": []}))["returnValue"]
print("cast ids", [x for x in r if "Movie" not in x][:6])
