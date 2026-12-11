# Prints the object name of every actor in the current level.
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
raw = m.call("editor_toolset.toolsets.scene.SceneTools", "find_actors", {"name": "", "tag": "", "collision_channels": []})
refs = [r["refPath"] for r in json.loads(raw)["returnValue"]]
names = [r.rsplit(".", 1)[-1] for r in refs]
print("TOTAL", len(names))
groups = Counter(n.rsplit("_", 1)[0] if n.rsplit("_", 1)[-1].isdigit() else n for n in names)
for k, v in sorted(groups.items()):
    print("%-55s %d" % (k, v))
print("---NON-STATICMESH")
for n in names:
    if not n.startswith(("StaticMeshActor", "Brush", "SM_", "BP_SM")):
        print(n)
