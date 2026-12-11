# Try the variable getter forms for the bCanHit guard on HitPlayer.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
AS = "editor_toolset.toolsets.asset.AssetTools"
P = "/Game/Prototype/Blueprints/Greel/BP_EnemyBase_Greel.BP_EnemyBase_Greel"

BODY = """    (|SetbCanHit false)
    (Game|Damage|ApplyDamage (Variables|Default|GetPlayerRef) (Variables|Default|GetContactDamage))
    (Niagara|SpawnSystemAtLocation "/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit2.NS_Free_Magic_Hit2" (Transformation|GetActorLocation (Variables|Default|GetPlayerRef)))
    (Utilities|FlowControl|Delay 1.0)
    (|SetbCanHit true)))"""

m.init()
for n in json.loads(m.call(B, "find_nodes", {"graph": {"refPath": P + ":EventGraph"}, "title": "HitPlayer"}))["returnValue"]:
    for x in json.loads(m.call(B, "get_connected_subgraph", {"node": n}))["returnValue"]:
        m.call(B, "delete_node", {"node": {"refPath": x["node"]["refPath"]}})
    m.call(B, "delete_node", {"node": {"refPath": n["refPath"]}})

m.call(B, "add_event", {"blueprint": {"refPath": P}, "event_name": "HitPlayer"})
for cond in ("(if (Variables|Default|GetbCanHit)", "(if (Utilities|EqualEqual(Boolean) (Variables|Default|GetbCanHit) true)"):
    r = m.call(B, "write_graph_dsl", {"graph": {"refPath": P + ":EventGraph"},
                                     "code": "(event Custom|HitPlayer\n  " + cond + "\n" + BODY})
    print(cond[:40], "->", r[:160])
    if '{"returnValue":null}' in r:
        break
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": P}})[:200])
print("save", m.call(AS, "save_assets", {"asset_paths": [P]})[:60])
