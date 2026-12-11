# §7.1: bind the spawned enemy's OnEnemyDied to this zone's OnEnemyDied event.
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
    pa, pb = pins_of(a), pins_of(b)
    src = pa[(an, ad)]
    dst = pb[(bn, bd)]
    print(" connect", an, "->", bn, call("connect_pins", {"output_pin": src, "input_pin": dst})[:120])


def find(title):
    r = json.loads(call("find_nodes", {"graph": GRAPH, "title": title}))["returnValue"]
    return [x["refPath"] if isinstance(x, dict) else x for x in r]


def create(type_id, x, y):
    r = json.loads(call("create_node", {"graph": GRAPH, "type_id": type_id,
                                        "pos": {"x": x, "y": y}}))["returnValue"]
    return r["refPath"]


m.init()

spawn = [n for n in find("Spawn") if "SpawnActorFromClass" in n]
setalive = find("Set AliveCount")
print("spawn", spawn)
print("setalive", setalive)
spawn, setalive = spawn[0], setalive[-1]

cast = create("Utilities|Casting|CastToBP_EnemyBase_Greel", 900, 0)
binde = create("Default|BindEventtoOnEnemyDied", 1200, 0)
cev = create("EventDispatchers|CreateEvent", 1200, 200)
connect(cev, "OutputDelegate", "EGPD_Output", binde, "Delegate", "EGPD_Input")
print("createevent fn:", call("set_create_event_function", {"node": {"refPath": cev},
                                                            "function_name": "OnEnemyDied"})[:200])
print("cast pins", list(pins_of(cast)))
print("bind pins", list(pins_of(binde)))

call("break_pins", {"output_pin": pins_of(spawn)[("then", "EGPD_Output")],
                    "input_pin": pins_of(setalive)[("execute", "EGPD_Input")]})
connect(spawn, "then", "EGPD_Output", cast, "execute", "EGPD_Input")
connect(cast, "then", "EGPD_Output", binde, "execute", "EGPD_Input")
connect(binde, "then", "EGPD_Output", setalive, "execute", "EGPD_Input")
connect(spawn, "ReturnValue", "EGPD_Output", cast, "Object", "EGPD_Input")
connect(cast, "AsBP Enemy Base Greel", "EGPD_Output", binde, "self", "EGPD_Input")

print("compile", call("compile_blueprint", {"blueprint": {"refPath": BP}})[:400])
