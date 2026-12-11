# Prints labels of the actors that may be part of the Greel combat work.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

REFS = [
    "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel.Actor_1",
    "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel.BP_SpawnMarker_Greel_C_1",
    "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel.BP_SpawnMarker_Greel_C_2",
    "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel.BP_SpawnMarker_Greel_C_3",
    "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel.BP_SpawnMarker_Greel_C_4",
    "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel.BP_ZoneWaveManager_Greel_C_2",
]

m.init()
for r in REFS:
    obj = {"refPath": r}
    lbl = m.call("editor_toolset.toolsets.actor.ActorTools", "get_label", {"actor": obj})
    tags = m.call("editor_toolset.toolsets.actor.ActorTools", "get_tags", {"actor": obj})
    tr = m.call("editor_toolset.toolsets.actor.ActorTools", "get_actor_transform", {"actor": obj})
    print(r.rsplit(".", 1)[-1], "|", lbl, "|", tags, "|", str(tr)[:200])
