# §7.1: rewrite the two graphs so the calls target this blueprint, not a class.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"


def g(name):
    return {"refPath": BP + ":" + name}


m.init()

SPAWN_WAVE = """(fn SpawnWave ()
  (for i (range 0 (Variables|Default|GetWaveSize))
    (CallFunction|SpawnEnemy :self self)))
"""

EVENT_GRAPH = """(event Custom|OnEnemyDied
  (Variables|Default|SetAliveCount (- (Variables|Default|GetAliveCount) 1))
  (if (<= (Variables|Default|GetAliveCount) 0)
    (CallFunction|StartNextWave :self self)))
"""

for name, dsl in (("SpawnWave", SPAWN_WAVE), ("EventGraph", EVENT_GRAPH)):
    print(name, m.call(B, "write_graph_dsl", {"graph": g(name), "code": dsl}).replace("\r\n", " ")[:200])

print(m.call(B, "compile_blueprint", {"blueprint": {"refPath": BP}})[:300])
for name in ("SpawnWave", "EventGraph"):
    print("===", name)
    print(json.loads(m.call(B, "read_graph_dsl", {"graph": g(name)}))["returnValue"])
