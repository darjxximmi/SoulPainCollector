# §7.1: finish the zone wave manager graphs + the enemy-death bind.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel"
REF = {"refPath": BP + ".BP_ZoneWaveManager_Greel"}


def g(name):
    return {"refPath": BP + ".BP_ZoneWaveManager_Greel:" + name}


m.init()

print("== add SpawnWave")
print(m.call(B, "add_function_graph", {"blueprint": REF, "name": "SpawnWave"})[:200])

for f in ("SpawnWave", "StartNextWave"):
    r = m.call(B, "find_node_types", {"graph": g("StartZone"), "type_id_filter": f, "context_pins": []})
    ids = [x for x in json.loads(r)["returnValue"] if "Movie" not in x]
    print(f, ids[:6])
