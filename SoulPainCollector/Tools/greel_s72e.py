# §7.2: open the gate by hiding it and turning its collision off (the Open event name
# collides with a UI function, so the director drives the gate actor directly).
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
      (bind gate (Utilities|Array|Get(acopy) gates g))
      (Rendering|SetActorHiddenInGame :self gate :bNewHidden true)
      (Collision|SetCollisionEnabled :self (Utilities|Array|Get(acopy) (Actor|GetComponentsByClass gate "/Script/Engine.StaticMeshComponent") 0) :NewType "NoCollision"))
    (CallFunction|ArmBossTrigger :self self)
    (else
      (Variables|Default|SetZoneIndex (+ (Variables|Default|GetZoneIndex) 1))
      (CallFunction|StartNextZone :self self))))
"""

m.init()
print(m.call(B, "write_graph_dsl", {"graph": {"refPath": DIR + ":HandleZoneCleared"},
                                   "code": HANDLE_CLEARED}).replace("\r\n", " ")[:400])
print("compile", m.call(B, "compile_blueprint", {"blueprint": {"refPath": DIR}})[:500])
print(json.loads(m.call(B, "read_graph_dsl", {"graph": {"refPath": DIR + ":HandleZoneCleared"}}))["returnValue"])
print(m.call(A, "save_assets", {"asset_paths": [DIR, GATE]})[:100])
