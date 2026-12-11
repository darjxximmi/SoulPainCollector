# §7.2: fix HandleZoneCleared's gate call and StartNextZone's delegate bind.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
A = "editor_toolset.toolsets.asset.AssetTools"
D = "/Game/Prototype/Blueprints/Greel"
DIR = D + "/BP_WaveDirector_Greel.BP_WaveDirector_Greel"
GATE = D + "/BP_ZoneGate.BP_ZoneGate"

HANDLE_CLEARED = """(fn HandleZoneCleared ()
  (bind zones (Variables|Default|GetZones))
  (bind gates (Actor|GetAllActorsOfClass :ActorClass "/Game/Prototype/Blueprints/Greel/BP_ZoneGate.BP_ZoneGate_C"))
  (if (>= (Variables|Default|GetZoneIndex) (- (Utilities|Array|Length zones) 1))
    (for g (range 0 (Utilities|Array|Length gates))
      (bind gate (Utilities|Casting|CastToBP_ZoneGate (Utilities|Array|Get(acopy) gates g)))
      (Class|BPZoneGate|Open gate))
    (CallFunction|ArmBossTrigger :self self)
    (else
      (Variables|Default|SetZoneIndex (+ (Variables|Default|GetZoneIndex) 1))
      (CallFunction|StartNextZone :self self))))
"""


def pins_of(ref):
    d = json.loads(m.call(B, "get_node_infos", {"nodes": [{"refPath": ref}]}))["returnValue"][0]
    out = {}
    for p in d.get("input_pins", []) + d.get("output_pins", []):
        out[(p["name"], p["pin_id"]["direction"])] = p["pin_id"]
    return out


def connect(graph, a, an, ad, b, bn, bd):
    pa, pb = pins_of(a), pins_of(b)
    pin_a = pa.get((an, ad))
    pin_b = pb.get((bn, bd))
    if pin_a is None or pin_b is None:
        print(" MISSING PIN", an, bn, list(pa), list(pb))
        return
    print(" connect", an, "->", bn,
          m.call(B, "connect_pins", {"output_pin": pin_a, "input_pin": pin_b})[:70])


m.init()

print(m.call(B, "write_graph_dsl", {"graph": {"refPath": DIR + ":HandleZoneCleared"},
                                   "code": HANDLE_CLEARED}).replace("\r\n", " ")[:300])

# StartNextZone: give the Bind Event node a Create Event for HandleZoneCleared.
g = {"refPath": DIR + ":StartNextZone"}
nodes = json.loads(m.call(B, "find_nodes", {"graph": g, "title": "Create Event"}))["returnValue"]
if not nodes:
    cev = json.loads(m.call(B, "create_node", {"graph": g, "type_id": "EventDispatchers|CreateEvent",
                                               "pos": {"x": 900, "y": 260}}))["returnValue"]["refPath"]
else:
    cev = nodes[0]["refPath"]
print("createevent", cev)
print(m.call(B, "set_create_event_function", {"node": {"refPath": cev},
                                              "function_name": "HandleZoneCleared"})[:150])
binds = json.loads(m.call(B, "find_nodes", {"graph": g, "title": "Bind Event"}))["returnValue"]
bind = binds[0]["refPath"]
print("bind", bind)
connect(g, cev, "OutputDelegate", "EGPD_Output", bind, "Delegate", "EGPD_Input")

print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": DIR}})[:400])
for name in ("StartNextZone", "HandleZoneCleared"):
    print("===", name)
    print(json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": DIR + ":" + name}}))["returnValue"])
print(m.call(A, "save_assets", {"asset_paths": [DIR, GATE]})[:100])
