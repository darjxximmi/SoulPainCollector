# §7.2 + §7.3 graphs: gate Close/Open, director StartNextZone/HandleZoneCleared.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
D = "/Game/Prototype/Blueprints/Greel"
DIR = D + "/BP_WaveDirector_Greel.BP_WaveDirector_Greel"
GATE = D + "/BP_ZoneGate.BP_ZoneGate"

GATE_DSL = """(event Custom|Close
  (Rendering|SetActorHiddenInGame :self self :bNewHidden false)
  (Collision|SetCollisionEnabled :self (Variables|Default|GetCube) :NewType "QueryAndPhysics"))

(event Custom|Open
  (Rendering|SetActorHiddenInGame :self self :bNewHidden true)
  (Collision|SetCollisionEnabled :self (Variables|Default|GetCube) :NewType "NoCollision"))
"""

START_NEXT_ZONE = """(fn StartNextZone ()
  (bind zones (Variables|Default|GetZones))
  (if (< (Variables|Default|GetZoneIndex) (Utilities|Array|Length zones))
    (bind elem (Utilities|Array|Get(acopy) zones (Variables|Default|GetZoneIndex)))
    (bind zone (Utilities|Casting|CastToBP_ZoneWaveManager_Greel elem))
    (Default|BindEventtoOnZoneCleared zone (EventDispatchers|CreateEvent))
    (Class|BPZoneWaveManagerGreel|StartZone zone)))
"""

HANDLE_CLEARED = """(fn HandleZoneCleared ()
  (bind zones (Variables|Default|GetZones))
  (bind gates (Actor|GetAllActorsOfClass :ActorClass "/Game/Prototype/Blueprints/Greel/BP_ZoneGate.BP_ZoneGate_C"))
  (if (>= (Variables|Default|GetZoneIndex) (- (Utilities|Array|Length zones) 1))
    (for g (range 0 (Utilities|Array|Length gates))
      (Class|BPZoneGate|Open (Utilities|Array|Get(acopy) gates g)))
    (CallFunction|ArmBossTrigger :self self)
    (else
      (Variables|Default|SetZoneIndex (+ (Variables|Default|GetZoneIndex) 1))
      (CallFunction|StartNextZone :self self))))
"""


def call(tool, args):
    r = m.call(B, tool, args)
    print(tool, "->", r.replace("\r\n", " ")[:240])
    return r


m.init()

call("write_graph_dsl", {"graph": {"refPath": GATE + ":EventGraph"}, "code": GATE_DSL})
call("compile_blueprint", {"blueprint": {"refPath": GATE}})

call("write_graph_dsl", {"graph": {"refPath": DIR + ":StartNextZone"}, "code": START_NEXT_ZONE})
call("write_graph_dsl", {"graph": {"refPath": DIR + ":HandleZoneCleared"}, "code": HANDLE_CLEARED})

for gname in ("StartNextZone", "HandleZoneCleared"):
    g = {"refPath": DIR + ":" + gname}
    print("===", gname)
    print(json.loads(call("read_graph_dsl", {"graph": g}))["returnValue"])

print("compile", call("compile_blueprint", {"blueprint": {"refPath": DIR}})[:400])
print(call("save_assets", {"asset_paths": [DIR, GATE]})[:100])
