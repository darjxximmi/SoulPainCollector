# Saves the Greel map and checks that the combat actors are gone.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
print("save:", m.call("editor_toolset.toolsets.asset.AssetTools", "save_assets",
                      {"asset_paths": ["/Game/Maps/L_Greel_Map_v2"]}))
raw = m.call("editor_toolset.toolsets.scene.SceneTools", "find_actors", {"name": "", "tag": "", "collision_channels": []})
names = [r["refPath"].rsplit(".", 1)[-1] for r in json.loads(raw)["returnValue"]]
print("total actors", len(names))
print("greel actors", [n for n in names if "Greel" in n or n.startswith("Actor_")])
