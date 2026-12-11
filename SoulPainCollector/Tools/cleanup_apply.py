# Removes the Greel combat actors from the level, saves the level, deletes the Greel blueprints.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

ACTORS = [
    "Actor_1",
    "BP_SpawnMarker_Greel_C_1",
    "BP_SpawnMarker_Greel_C_2",
    "BP_SpawnMarker_Greel_C_3",
    "BP_SpawnMarker_Greel_C_4",
    "BP_ZoneWaveManager_Greel_C_2",
]
BASE = "/Game/Maps/L_Greel_Map_v2.L_Greel_Map_v2:PersistentLevel."
LEVEL = "/Game/Maps/L_Greel_Map_v2"

m.init()
for a in ACTORS:
    r = m.call("editor_toolset.toolsets.scene.SceneTools", "remove_from_scene", {"actor": {"refPath": BASE + a}})
    print("remove", a, r)

print("save level:", m.call("editor_toolset.toolsets.asset.AssetTools", "save_assets", {"paths": [LEVEL]}))

print("delete folder:", m.call("editor_toolset.toolsets.asset.AssetTools", "delete",
                               {"path": "/Game/Prototype/Blueprints/Greel"}))
print("exists:", m.call("editor_toolset.toolsets.asset.AssetTools", "exists",
                        {"path": "/Game/Prototype/Blueprints/Greel"}))
