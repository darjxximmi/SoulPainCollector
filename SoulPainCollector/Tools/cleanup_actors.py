# Lists every actor in the current level with its label and class path.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
raw = m.call("editor_toolset.toolsets.scene.SceneTools", "find_actors", {"name": "", "tag": "", "collision_channels": []})
refs = [r["refPath"] for r in json.loads(raw)["returnValue"]]
print("count", len(refs))
rows = []
for ref in refs:
    obj = {"refPath": ref}
    lbl = m.call("editor_toolset.toolsets.actor.ActorTools", "get_label", {"actor": obj})
    cls = m.call("editor_toolset.toolsets.object.ObjectTools", "get_class", {"object": obj})
    rows.append((lbl, cls))
for lbl, cls in rows:
    print("%-60s %s" % (str(lbl)[:60], str(cls)[:160]))
json.dump(rows, open(os.path.join(os.environ.get("TEMP", "/tmp"), "greel_actors_list.json"), "w"))
