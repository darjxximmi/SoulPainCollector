# Try argument orders for BindEventtoOnEnemyDied.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"

HEAD = """(fn SpawnEnemy ()
  (bind _outactors (Actor|GetAllActorsWithTag (Variables|Default|GetSpawnTag)))
  (if (> (Utilities|Array|Length _outactors) 0)
    (Variables|Default|SetSpawnMarker (Utilities|Array|RandomArrayItem _outactors))
    (else
      (Variables|Default|SetSpawnMarker self)))
  (bind _enemy (Utilities|Casting|CastToBP_EnemyBase_Greel (Game|SpawnActorfromClass (Utilities|Array|RandomArrayItem (Variables|Default|GetEnemyClasses)) (Transformation|GetActorTransform (Variables|Default|GetSpawnMarker)) "Undefined" "MultiplyWithRoot" self)))
"""

VARIANTS = {
    "delegate_first": "  (Default|BindEventtoOnEnemyDied (EventDispatchers|CreateEvent) _enemy)\n  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))\n",
    "returnvalue_name": "  (bind _returnvalue (Utilities|Casting|CastToBP_EnemyBase_Greel self))\n  (Default|BindEventtoOnEnemyDied _returnvalue (EventDispatchers|CreateEvent))\n  (Variables|Default|SetAliveCount (+ (Variables|Default|GetAliveCount) 1)))\n",
}

m.init()
for name, tail in VARIANTS.items():
    r = m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":SpawnEnemy"}, "code": HEAD + tail})[:220]
    print(name, "->", r)
    d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":SpawnEnemy"}}))["returnValue"].replace("\\n", "\n")
    print("   ", [l.strip() for l in d.split("\n") if "Bind" in l])
