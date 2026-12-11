# BeginPlay: scan timer plus "flash off at start" so the flashes only play on a shot.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/BP_Hero.BP_Hero"
G = {"refPath": P + ":EventGraph"}

CODE = """(event EventBeginPlay
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AutoShoot" :Time 0.15 :bLooping true)
  (Components|Activation|Deactivate (Variables|Default|GetFlashL))
  (Components|Activation|Deactivate (Variables|Default|GetFlashR)))
"""

m.init()
for f in json.loads(m.call(B, "find_nodes", {"graph": G, "title": "EventBeginPlay"}))["returnValue"]:
    for n in {x["node"]["refPath"] for x in json.loads(m.call(B, "get_connected_subgraph", {"node": f}))["returnValue"]}:
        m.call(B, "delete_node", {"node": {"refPath": n}})
m.call(B, "add_event", {"blueprint": {"refPath": P}, "event_name": "EventBeginPlay"})
print(m.call(B, "write_graph_dsl", {"graph": G, "code": CODE})[:200])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:300])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:60])
