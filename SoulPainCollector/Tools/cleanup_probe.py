# Shows the current level and every actor in it.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
d = m.call("", "describe_toolset", {"toolset_name": "editor_toolset.toolsets.programmatic.ProgrammaticToolset"})
data = json.loads(d)
for t in data.get("tools", []):
    print(t["name"], json.dumps(t.get("inputSchema", {}))[:900])

print("LEVEL:", m.call("editor_toolset.toolsets.scene.SceneTools", "get_current_level", {}))
res = m.call("editor_toolset.toolsets.scene.SceneTools", "find_actors", {"name": "", "tag": "", "collision_channels": []})
print("ACTORS RAW:", str(res)[:3000])
