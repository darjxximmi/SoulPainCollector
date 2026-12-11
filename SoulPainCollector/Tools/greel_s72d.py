# §7.2: call BP_ZoneGate Open on each gate actor, and name the StartNextZone Create Event.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
A = "editor_toolset.toolsets.asset.AssetTools"
D = "/Game/Prototype/Blueprints/Greel"
DIR = D + "/BP_WaveDirector_Greel.BP_WaveDirector_Greel"
GATE = D + "/BP_ZoneGate.BP_ZoneGate"


def pins_of(ref):
    d = json.loads(m.call(B, "get_node_infos", {"nodes": [{"refPath": ref}]}))["returnValue"][0]
    out = {}
    for p in d.get("input_pins", []) + d.get("output_pins", []):
        out.setdefault(p["name"], p["pin_id"])
    return out


def connect(a, an, b, bn):
    pa, pb = pins_of(a), pins_of(b)
    if an not in pa or bn not in pb:
        print(" MISSING", an, bn, list(pa), list(pb))
        return
    print(" connect", an, "->", bn,
          m.call(B, "connect_pins", {"output_pin": pa[an], "input_pin": pb[bn]})[:70])


def find(graph, title):
    r = json.loads(m.call(B, "find_nodes", {"graph": graph, "title": title}))["returnValue"]
    return [x["refPath"] for x in r]


m.init()

# 1) StartNextZone: the delegate is connected now, so name the Create Event function.
g = {"refPath": DIR + ":StartNextZone"}
cev = find(g, "Create Event")[0]
print("fn:", m.call(B, "set_create_event_function", {"node": {"refPath": cev},
                                                    "function_name": "HandleZoneCleared"})[:200])

# 2) HandleZoneCleared: replace MenuAnchor Open with BP_ZoneGate Open.
h = {"refPath": DIR + ":HandleZoneCleared"}
for n in find(h, "Open"):
    print("delete", n.split(".")[-1], m.call(B, "delete_node", {"node": {"refPath": n}})[:60])
opennode = json.loads(m.call(B, "create_node", {
    "graph": h, "type_id": "Class|BPZoneGate|Open", "pos": {"x": 1200, "y": 0},
    "declaring_class": {"refPath": GATE + "_C"}}))["returnValue"]["refPath"]
print("open node", opennode.split(".")[-1], list(pins_of(opennode)))

loop = [n for n in find(h, "For Loop") if "Macro" in n]
cast = [n for n in find(h, "Cast") if "ZoneGate" in n]
print("loop", loop, "cast", cast)
connect(loop[0], "LoopBody", opennode, "execute")
connect(cast[0], "AsBP ZoneGate", opennode, "self")

print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": DIR}})[:400])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": DIR + ":HandleZoneCleared"}}))["returnValue"])
print(m.call(A, "save_assets", {"asset_paths": [DIR, GATE]})[:100])
