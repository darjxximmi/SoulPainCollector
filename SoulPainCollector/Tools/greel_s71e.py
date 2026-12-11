# §7.1: rebuild SpawnEnemy's cast/bind/CreateEvent chain once, without duplicates.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
BP = "/Game/Prototype/Blueprints/Greel/BP_ZoneWaveManager_Greel.BP_ZoneWaveManager_Greel"
GRAPH = {"refPath": BP + ":SpawnEnemy"}


def call(tool, args):
    return m.call(B, tool, args)


def pins_of(ref):
    d = json.loads(call("get_node_infos", {"nodes": [{"refPath": ref}]}))["returnValue"][0]
    out = {}
    for p in d.get("input_pins", []) + d.get("output_pins", []):
        out[(p["name"], p["pin_id"]["direction"])] = p["pin_id"]
    return out


def connect(a, an, ad, b, bn, bd):
    src = pins_of(a)[(an, ad)]
    dst = pins_of(b)[(bn, bd)]
    print(" connect", an, "->", bn, call("connect_pins", {"output_pin": src, "input_pin": dst})[:80])


def find(title):
    r = json.loads(call("find_nodes", {"graph": GRAPH, "title": title}))["returnValue"]
    return [x["refPath"] for x in r if isinstance(x, dict)]


def create(type_id, x, y):
    r = json.loads(call("create_node", {"graph": GRAPH, "type_id": type_id,
                                        "pos": {"x": x, "y": y}}))["returnValue"]
    return r["refPath"]


m.init()

doomed = find("Cast") + find("Bind Event") + find("Create Event")
for n in doomed:
    call("delete_node", {"node": {"refPath": n}})
print("deleted", len(doomed))

spawn = [n for n in find("Spawn") if "SpawnActorFromClass" in n][0]
setalive = find("Set AliveCount")[-1]

cast = create("Utilities|Casting|CastToBP_EnemyBase_Greel", 900, 0)
bind = create("Default|BindEventtoOnEnemyDied", 1200, 0)
cev = create("EventDispatchers|CreateEvent", 1200, 200)

connect(spawn, "then", "EGPD_Output", cast, "execute", "EGPD_Input")
connect(cast, "then", "EGPD_Output", bind, "execute", "EGPD_Input")
connect(bind, "then", "EGPD_Output", setalive, "execute", "EGPD_Input")
connect(spawn, "ReturnValue", "EGPD_Output", cast, "Object", "EGPD_Input")
connect(cev, "OutputDelegate", "EGPD_Output", bind, "Delegate", "EGPD_Input")
print("fn:", call("set_create_event_function", {"node": {"refPath": cev},
                                               "function_name": "OnEnemyDied"})[:200])
connect(cast, "AsBP Enemy Base Greel", "EGPD_Output", bind, "self", "EGPD_Input")

print("compile", call("compile_blueprint", {"blueprint": {"refPath": BP}})[:300])
print(json.loads(call("read_graph_dsl", {"graph": GRAPH}))["returnValue"])
