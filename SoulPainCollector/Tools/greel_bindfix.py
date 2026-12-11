# Repair the delegate pin on BindEventtoOnEnemyDied with a Create Event node.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
P = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
G = {"refPath": P + ":SpawnEnemy"}

m.init()
nodes = json.loads(m.call(B, "find_nodes", {"graph": G, "title": ""}))
print([(n.get("title"), n.get("refPath", "").split(".")[-1]) for n in nodes["returnValue"]])
for n in nodes["returnValue"]:
    if "Bind Event" in (n.get("title") or ""):
        target = n
        break
info = m.call(B, "get_node_infos", {"nodes": [{"refPath": target["refPath"]}]})
print(info[:1500])
