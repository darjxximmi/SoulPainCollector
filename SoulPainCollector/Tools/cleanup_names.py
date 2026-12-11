# Prints names of all tools in the actor, scene, object and programmatic toolsets.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mcp_call as m

m.init()
for name in (
    "editor_toolset.toolsets.actor.ActorTools",
    "editor_toolset.toolsets.scene.SceneTools",
    "editor_toolset.toolsets.object.ObjectTools",
    "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
):
    d = m.call("", "describe_toolset", {"toolset_name": name})
    try:
        data = json.loads(d)
    except Exception:
        print("RAW", name, str(d)[:200])
        continue
    print("=== " + name)
    for t in data.get("tools", []):
        print("  " + t["name"])
