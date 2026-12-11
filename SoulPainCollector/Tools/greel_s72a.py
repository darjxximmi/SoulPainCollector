# §7.2 + §7.3: create BP_WaveDirector_Greel and BP_ZoneGate, add their members.
import json
import sys

sys.path.insert(0, "Tools")
import mcp_call as m

B = "editor_toolset.toolsets.blueprint.BlueprintTools"
A = "editor_toolset.toolsets.asset.AssetTools"
AR = "editor_toolset.toolsets.actor.ActorTools"
DIR = "/Game/Prototype/Blueprints/Greel"
DIRBP = {"refPath": DIR + "/BP_WaveDirector_Greel.BP_WaveDirector_Greel"}
GATEBP = {"refPath": DIR + "/BP_ZoneGate.BP_ZoneGate"}


def call(toolset, tool, args):
    r = m.call(toolset, tool, args)
    print(tool, "->", r.replace("\r\n", " ")[:200])
    return r


m.init()

for name in ("BP_WaveDirector_Greel", "BP_ZoneGate"):
    print(call(A, "exists", {"path": DIR + "/" + name}).replace("\r\n", " "))

call(B, "create", {"folder_path": DIR, "asset_name": "BP_WaveDirector_Greel",
                   "asset_type": "/Script/Engine.Actor"})
call(B, "create", {"folder_path": DIR, "asset_name": "BP_ZoneGate",
                   "asset_type": "/Script/Engine.Actor"})

# --- director members
for v, a in ((("Zones", "array"), {"blueprint": DIRBP, "name": "Zones",
                                   "object_class": "/Script/Engine.Actor",
                                   "container_type": "Array"}),
             (("ZoneIndex", "int"), {"blueprint": DIRBP, "name": "ZoneIndex",
                                     "type_name": "int"})):
    pass

call(B, "add_object_variable", {"blueprint": DIRBP, "name": "Zones",
                                "object_class": "/Script/Engine.Actor",
                                "container_type": "Array"})
call(B, "add_variable", {"blueprint": DIRBP, "name": "ZoneIndex", "type_name": "int"})
for f in ("StartNextZone", "HandleZoneCleared", "ArmBossTrigger"):
    call(B, "add_function_graph", {"blueprint": DIRBP, "graph_name": f})

# --- gate: cube mesh component under the root
comps = call(AR, "get_components", {"actor": {"refPath": DIR + "/BP_ZoneGate.Default__BP_ZoneGate_C"}})
print(comps[:400])
call(AR, "add_component", {"owner": GATEBP, "component_type": "StaticMeshComponent", "name": "Cube"})
call(AR, "set_parent_component", {"owner": GATEBP, "component": "Cube", "parent": "DefaultSceneRoot"})
print(call(AR, "get_components", {"actor": {"refPath": DIR + "/BP_ZoneGate.Default__BP_ZoneGate_C"}})[:500])

for e in ("Close", "Open"):
    call(B, "add_event", {"blueprint": GATEBP, "name": e})

print(call(A, "save_assets", {"asset_paths": [DIR + "/BP_WaveDirector_Greel", DIR + "/BP_ZoneGate"]}))
