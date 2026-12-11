# Prints the schema of the scene tools we need.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
d = m.call("", "describe_toolset", {"toolset_name": "editor_toolset.toolsets.scene.SceneTools"})
data = json.loads(d)
want = ("get_current_level", "find_actors", "remove_from_scene", "get_folders", "get_actors_in_folder")
for t in data.get("tools", []):
    if any(t["name"].endswith(w) for w in want):
        print(t["name"])
        print("  ", (t.get("description") or "").replace("\n", " ")[:300])
        print("   in:", json.dumps(t.get("inputSchema", {})))
