# Checks whether BP_Hero still holds the guide's auto-shoot graph, and who uses the old Combat enemies.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
O = "editor_toolset.toolsets.object.ObjectTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"

m.init()
try:
    d = json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": P + ":EventGraph"}}))["returnValue"]
    d = d.replace("\\n", "\n")
except Exception as e:
    d = "ERR " + str(e)
for key in ("AutoShoot", "FireDualPistols", "SetTimer", "Muzzle"):
    print(key, ":", key in d)
print("len", len(d))
print(d[:600])

for a in ("/Game/Prototype/Blueprints/Combat/BP_Enemy_Rusher",
          "/Game/Prototype/Blueprints/Combat/BP_Enemy_Caster",
          "/Game/Prototype/Blueprints/Combat/BP_EnemyBase",
          "/Game/Prototype/Blueprints/Combat/BP_WaveManager",
          "/Game/Prototype/Blueprints/Combat/BP_ZoneWaveManager"):
    print(a, "->", m.call(AS, "get_referencers", {"path": a})[:300])
